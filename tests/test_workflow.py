from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event
from unittest.mock import patch

from fastapi.testclient import TestClient
import pytest

from labshift.app import create_app
from labshift.scenario import fixture
from labshift.store import Store
from labshift.workflow import evaluate


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(db_path=tmp_path / "test.sqlite")) as connection:
        yield connection


def new(client, **values):
    response = client.post("/api/runs", json=values)
    assert response.status_code == 201, response.text
    return response.json()


def transition(client, state, action, key=None):
    response = client.post(f"/api/runs/{state['id']}/events", json={
        "type": action, "expected_epoch": state["epoch"], "key": key or action,
    })
    assert response.status_code == 200, response.text
    return response.json()


def decision(client, state, key="operator-review", decision="approve"):
    return client.post(f"/api/runs/{state['id']}/decisions", json={
        "decision": decision, "expected_epoch": state["epoch"], "key": key,
        "recommendation_id": state["recommendation"]["id"],
    })


def test_cancellation_rebooking_and_old_approval(client):
    assert client.get("/api/runs/current").status_code == 404
    start = new(client)
    assert start["recommendation"]["status"] == "hold"
    assert len(start["forecast"]["points"]) == 96
    assert len(start["sources"]) == 5
    cancel = transition(client, start, "cancel")
    assert cancel["recommendation"]["status"] == "review"
    assert cancel["optimization"]["baseline_kwh"] == 3.6
    assert cancel["optimization"]["optimized_kwh"] == 1.6
    assert cancel["optimization"]["savings_kwh"] == 2
    assert cancel["optimization"]["reduction_percent"] == 55.6
    assert cancel["validation"]["passed"]
    assert cancel["optimization"]["candidates"][0]["forecast_room_kwh"] >= 2.4
    assert cancel["forecast"]["comparison_reconciliation"]["slots"] == 6
    held = transition(client, cancel, "rebook")
    assert held["recommendation"]["status"] == "hold"
    assert held["optimization"]["savings_kwh"] == 0
    assert "13:30" in held["recommendation"]["reason"]
    assert any(item["status"] == "invalidated" and item["id"] == cancel["recommendation"]["id"]
               for item in held["recommendation_history"])
    stale = decision(client, cancel)
    assert stale.status_code == 409
    audit = client.get(f"/api/runs/{start['id']}").json()["audit"]
    assert audit[-1]["title"] == "Stale command rejected"


def test_at_start_approval_and_verification(client):
    cancelled = transition(client, new(client), "cancel")
    assert decision(client, cancelled, "early").status_code == 409
    vacant = transition(client, cancelled, "confirm_vacancy")
    assert vacant["as_of"].endswith("14:00:00+05:30")
    assert vacant["recommendation"]["can_approve"]
    response = decision(client, vacant)
    assert response.status_code == 200, response.text
    approved = response.json()
    assert approved["recommendation"]["status"] == "approved"
    assert decision(client, vacant).json()["recommendation"]["status"] == "approved"
    assert sum(a["title"] == "Advisory approved" for a in approved["audit"]) == 1
    readback = transition(client, approved, "observe_outcome")
    assert readback["outcome"]["origin"] == "simulated"
    assert readback["outcome"]["difference_kwh"] == 2.0


@pytest.mark.parametrize("event", ("occupancy", "stale", "protect", "meter_gap"))
def test_conservative_replay_branches(client, event):
    state = transition(client, new(client), "cancel")
    held = transition(client, state, event)
    assert held["recommendation"]["status"] == "hold"
    assert held["optimization"]["savings_kwh"] == 0


def test_weather_fallback_is_visible(client):
    state = transition(client, new(client), "cancel")
    updated = transition(client, state, "weather_gap")
    assert updated["forecast"]["weather_vintage"] is None
    assert "Weather" in updated["forecast"]["fallback_reason"]
    assert updated["optimization"]["savings_kwh"] == 2


def test_power_changes_are_computed_and_idempotent(client):
    start = new(client, active_w=2000)
    cancel = transition(client, start, "cancel", "same-event")
    retry = transition(client, start, "cancel", "same-event")
    assert retry["epoch"] == cancel["epoch"]
    assert retry["recommendation"]["id"] == cancel["recommendation"]["id"]
    assert [cancel["optimization"][k] for k in ("baseline_kwh", "optimized_kwh", "savings_kwh")] == [3, 1.4, 1.6]
    collision = client.post(f"/api/runs/{start['id']}/events", json={
        "type": "rebook", "expected_epoch": cancel["epoch"], "key": "same-event",
    })
    assert collision.status_code == 409


def test_input_validation_and_revision_rollback(client):
    start = new(client)
    cancelled = transition(client, start, "cancel")
    older = fixture().model_dump(mode="json")
    response = client.post(f"/api/runs/{start['id']}/inputs", json={
        "snapshot": older, "expected_epoch": cancelled["epoch"], "key": "rollback",
    })
    assert response.status_code == 409
    older["groups"][0]["standby_w"] = -1
    invalid = client.post(f"/api/runs/{start['id']}/inputs", json={
        "snapshot": older, "expected_epoch": cancelled["epoch"], "key": "invalid",
    })
    assert invalid.status_code == 422
    assert client.get(f"/api/runs/{start['id']}").json()["epoch"] == cancelled["epoch"]


def test_outside_origin_cannot_mutate(client):
    denied = client.post("/api/runs", json={}, headers={
        "Origin": "https://unrelated.example", "Sec-Fetch-Site": "cross-site",
    })
    assert denied.status_code == 403
    assert client.get("/api/runs/current").status_code == 404


def test_reset_preserves_previous_run_and_restart(tmp_path):
    path = tmp_path / "restart.sqlite"
    with TestClient(create_app(db_path=path)) as client:
        run = transition(client, new(client), "cancel")
        reset = new(client)
        assert reset["id"] != run["id"]
        assert client.get("/api/runs/current").json()["id"] == reset["id"]
    with TestClient(create_app(db_path=path)) as client:
        saved = client.get(f"/api/runs/{run['id']}").json()
        assert saved["recommendation_history"] == run["recommendation_history"]
        assert saved["audit"] == run["audit"]


def test_old_solver_cannot_publish_over_rebooking(tmp_path):
    store = Store(tmp_path / "race.sqlite")
    store.initialize()
    run = store.create()
    calculating, resume = Event(), Event()

    def delayed(snapshot):
        if snapshot.epoch == 2:
            calculating.set()
            assert resume.wait(10)
        return evaluate(snapshot)

    with patch("labshift.store.evaluate", side_effect=delayed), ThreadPoolExecutor(1) as pool:
        first = pool.submit(store.event, run["id"], "cancel", "slow", run["epoch"])
        try:
            assert calculating.wait(5)
            pending = store.get(run["id"])
            assert pending["recommendation"]["status"] == "pending"
            hold = store.event(run["id"], "rebook", "new-booking", pending["epoch"])
        finally:
            resume.set()
        result = first.result(timeout=10)
    assert result["recommendation"]["id"] == hold["recommendation"]["id"]
    assert store.get(run["id"])["recommendation"]["status"] == "hold"


def test_no_legacy_control_routes(client):
    for legacy in ("/fleet", "/resources", "/api/cctv/start"):
        assert client.get(legacy).status_code == 404
    assert client.get("/readyz").json()["storage"] == "sqlite-wal"

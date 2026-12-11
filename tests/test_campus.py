from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Event
from unittest.mock import patch

from fastapi.testclient import TestClient
import pytest

from labshift.app import create_app
from labshift.domain import Snapshot
from labshift.scenario import when
from labshift.store import Store
from labshift.validator import validate
from labshift.workflow import evaluate


@pytest.fixture
def client(tmp_path):
    with TestClient(create_app(db_path=tmp_path / "campus.db")) as client:
        yield client


def new(client, scenario="standard"):
    response = client.post("/api/runs", json={"scenario": scenario})
    assert response.status_code == 201, response.text
    return response.json()


def operation(client, run, action, data=None, key=None, status=200):
    response = client.post(f"/api/runs/{run['id']}/operations", json={
        "action": action, "data": data or {}, "key": key or f"{action}-{run['change_id']}",
        "expected_epoch": run["epoch"],
    })
    assert response.status_code == status, response.text
    return response.json()


def scenario_event(client, run, action):
    response = client.post(f"/api/runs/{run['id']}/events", json={
        "type": action, "expected_epoch": run["epoch"], "key": f"{action}-{run['change_id']}",
    })
    assert response.status_code == 200, response.text
    return response.json()


def approve(client, run, status=200):
    response = client.post(f"/api/runs/{run['id']}/decisions", json={
        "decision": "approve", "recommendation_id": run["recommendation"]["id"],
        "expected_epoch": run["epoch"], "key": f"approve-{run['change_id']}",
    })
    assert response.status_code == status, response.text
    return response.json()


def lab_window():
    return {"room_id": "lab-a", "start": when(14).isoformat(), "end": when(15).isoformat()}


def test_booking_cancel_and_replacement_share_decision_history(client):
    first = new(client)
    cancelled = operation(client, first, "booking_cancel", {"id": "lab-a-1400"})
    assert cancelled["optimization"]["savings_kwh"] == 2.0
    assert cancelled["recommendation"]["status"] == "review"
    replaced = operation(client, cancelled, "booking_create", lab_window())
    assert replaced["optimization"]["savings_kwh"] == 0
    assert replaced["recommendation"]["status"] == "hold"
    assert any(a["event_type"] == "booking_create" for a in replaced["audit"])
    assert any(a["status"] == "invalidated" for a in replaced["recommendation_history"])
    assert replaced["change_id"] > cancelled["change_id"]
    approve(client, cancelled, 409)


def test_room_reassignment_changes_service_scope(client):
    initial = new(client)
    first = operation(client, initial, "booking_cancel", {"id": "lab-b-1400"})
    reassign = operation(client, first, "booking_revise", {"id": "lab-a-1400", "room_id": "lab-b"})
    booking = next(b for b in reassign["bookings"] if b["id"] == "lab-a-1400")
    assert booking["room_id"] == "lab-b"
    assert booking["revision"] == 2
    assert reassign["optimization"]["savings_kwh"] == 2


def test_resource_approval_updates_energy_contextual_mobility_does_not(client):
    cancelled = operation(client, new(client), "booking_cancel", {"id": "lab-a-1400"})
    parked = operation(client, cancelled, "vehicle_entry", {"kind": "Car"})
    assert parked["recommendation"] == cancelled["recommendation"]
    assert parked["epoch"] == cancelled["epoch"]
    assert parked["change_id"] > cancelled["change_id"]
    requested = operation(client, parked, "lab_request", {**lab_window(), "attendees": 20})
    request = requested["campus"]["labs"]["requests"][-1]
    selected = next(item for item in request["options"] if item["room_id"] == "lab-a")
    booked = operation(client, requested, "lab_review", {
        "id": request["id"], "version": request["version"], "decision": "approve", "option_id": selected["id"],
    })
    assert booked["epoch"] == cancelled["epoch"] + 1
    assert booked["recommendation"]["status"] == "hold"
    assert any(b["id"] == request["id"] and b["status"] == "scheduled" for b in booked["bookings"])
    operation(client, booked, "booking_cancel", {"id": request["id"]}, status=422)


def test_debounced_occupancy_keeps_replay_and_energy_in_sync(client):
    run = scenario_event(client, new(client), "cancel")
    run = operation(client, run, "occupancy_sample", {"room_id": "lab-a", "count": 3, "mode": "replay"})
    assert run["campus"]["monitoring"]["lab-a"]["state"] == "occupied"
    assert run["recommendation"]["status"] == "hold"
    for index in range(3):
        run = operation(client, run, "occupancy_sample", {"room_id": "lab-a", "count": 0, "mode": "replay"})
        if index < 2:
            assert run["recommendation"]["status"] == "hold"
    assert run["campus"]["monitoring"]["lab-a"]["mode"] == "replay"
    assert run["campus"]["monitoring"]["lab-a"]["state"] == "vacant"
    assert run["recommendation"]["status"] == "review"
    assert run["optimization"]["savings_kwh"] == 2


def test_reported_equipment_updates_baseline_and_restriction_holds(client):
    cancelled = scenario_event(client, new(client), "cancel")
    reported = operation(client, cancelled, "equipment_state", {"group_id": "lab-a-workstations", "state": "standby"})
    assert reported["optimization"]["baseline_kwh"] == 1.6
    assert reported["optimization"]["savings_kwh"] == 0
    restricted = operation(client, cancelled, "equipment_protect",
                           {"group_id": "lab-a-workstations", "enabled": True}, status=409)
    assert "stale" in restricted["detail"].lower()
    restricted = operation(client, reported, "equipment_protect", {"group_id": "lab-a-workstations", "enabled": True})
    assert restricted["recommendation"]["status"] == "hold"
    assert restricted["optimization"]["plan"]["lab-a-workstations"] == ["active"] * 6
    operation(client, restricted, "equipment_state", {"group_id": "lab-a-essential", "state": "standby"}, status=422)


def test_meter_evidence_requires_complete_scope_and_preserves_review(client):
    vacant = scenario_event(client, scenario_event(client, new(client), "cancel"), "confirm_vacancy")
    approved = approve(client, vacant)
    run = approved
    for index in range(6):
        start = when(14) + timedelta(minutes=index * 15)
        run = operation(client, run, "meter_reading", {
            "group_id": "lab-a-workstations", "start": start.isoformat(),
            "end": (start + timedelta(minutes=15)).isoformat(), "wh": 100 if index < 4 else 600,
            "origin": "operator reported",
        })
        assert run["recommendation"]["id"] == approved["recommendation"]["id"]
        assert run["epoch"] == approved["epoch"]
        if index < 5:
            assert run["outcome"]["difference_kwh"] is None
    assert run["outcome"]["status"] == "complete"
    assert run["outcome"]["difference_kwh"] == 2
    assert run["outcome"]["origin"] == "operator reported"


def test_two_labs_use_shared_startup_constraint_and_independent_check(client):
    run = scenario_event(client, new(client, "multi-room"), "cancel")
    assert len(run["forecast_by_room"]) == 2
    assert len(run["optimization"]["candidates"]) == 2
    assert run["optimization"]["baseline_kwh"] == 6.0
    assert run["optimization"]["savings_kwh"] == pytest.approx(2.975)
    assert run["validation"]["passed"]
    assert any(check["code"] == "SHARED_CIRCUIT" and check["passed"] for check in run["validation"]["checks"])
    snapshot = Snapshot.model_validate({name: run[name] for name in Snapshot.model_fields})
    forged = {**run["optimization"]["plan"],
              "lab-a-workstations": ["standby"] * 4 + ["active"] * 2,
              "lab-b-workstations": ["standby"] * 4 + ["active"] * 2}
    result = validate(snapshot, forged)
    assert any(check["code"] == "SHARED_CIRCUIT" and not check["passed"] for check in result["checks"])


def test_context_write_during_energy_recompute_survives_publication(tmp_path):
    store = Store(tmp_path / "campus-race.db")
    store.initialize()
    run = store.create()
    calculating, resume = Event(), Event()

    def delayed(snapshot):
        calculating.set()
        assert resume.wait(10)
        return evaluate(snapshot)

    with patch("labshift.store.evaluate", side_effect=delayed), ThreadPoolExecutor(1) as pool:
        future = pool.submit(store.operations, run["id"], "booking_cancel", {"id": "lab-a-1400"}, "cancel-key", run["epoch"])
        try:
            assert calculating.wait(5)
            pending = store.get(run["id"])
            moved = store.operations(run["id"], "vehicle_entry", {"kind": "Car"}, "gate-key", pending["epoch"])
            assert moved["epoch"] == pending["epoch"]
            assert moved["change_id"] > pending["change_id"]
        finally:
            resume.set()
        finished = future.result(10)
    assert finished["recommendation"]["status"] == "review"
    assert finished["campus"]["mobility"] == moved["campus"]["mobility"]
    with TestClient(create_app(db_path=store.path)) as restarted:
        persisted = restarted.get(f"/api/runs/{run['id']}").json()
    assert persisted["change_id"] == finished["change_id"]


def test_configured_clip_redacts_path_and_uses_aggregate_evidence(tmp_path, monkeypatch):
    private_clip = tmp_path / "local-camera-file.avi"
    monkeypatch.setenv("LABSHIFT_AUTHORIZED_OCCUPANCY_CLIP", str(private_clip))
    with TestClient(create_app(db_path=tmp_path / "vision.db")) as client:
        run = scenario_event(client, new(client), "cancel")
        status = client.get("/api/vision/status").json()
        assert status["configured"] and "path" not in status

        def safe_detector(path, *, started_at, authorized, max_samples):
            assert path == private_clip and authorized and max_samples == 8
            return {"detector": "Test detector", "elapsed_ms": 1, "samples": [{
                "state": "occupied", "observed_at": started_at, "mode": "clip_inference",
                "count": 1, "reason": "At least one person was detected.",
            }]}

        with patch("labshift.vision_replay.analyze_clip", side_effect=safe_detector):
            response = client.post(f"/api/runs/{run['id']}/vision", json={
                "room_id": "lab-a", "key": "clip-1", "expected_epoch": run["epoch"],
            })
    assert response.status_code == 200, response.text
    assert response.json()["recommendation"]["status"] == "hold"
    assert response.json()["campus"]["monitoring"]["lab-a"]["mode"] == "clip_inference"
    assert str(private_clip) not in response.text


def test_controlled_host_requires_operator_key_for_writes(tmp_path, monkeypatch):
    monkeypatch.setenv("LABSHIFT_ALLOWED_HOSTS", "labshift.example.test")
    monkeypatch.delenv("LABSHIFT_OPERATOR_KEY", raising=False)
    database = tmp_path / "controlled.db"
    with pytest.raises(RuntimeError, match="operator key"):
        create_app(db_path=database)

    key = "test-only-host-key-123456789"
    monkeypatch.setenv("LABSHIFT_OPERATOR_KEY", key)
    origin = "https://labshift.example.test"
    with TestClient(create_app(db_path=database), base_url=origin) as client:
        assert client.get("/readyz").status_code == 200
        config = client.get("/api/config")
        assert config.json()["operator_required"]
        assert key not in config.text

        payload = {"scenario": "standard"}
        assert client.post("/api/runs", json=payload, headers={"origin": origin}).status_code == 403
        forbidden = {"origin": "https://other.example.test", "x-operator-key": key}
        assert client.post("/api/runs", json=payload, headers=forbidden).status_code == 403

        authorized = {"origin": origin, "x-operator-key": key}
        response = client.post("/api/runs", json=payload, headers=authorized)
        assert response.status_code == 201
        assert client.get("/api/runs/current").json()["id"] == response.json()["id"]

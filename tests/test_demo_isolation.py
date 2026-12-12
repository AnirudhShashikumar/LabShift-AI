"""Replay-session boundaries for the hosted synthetic demo."""

import sqlite3

from fastapi.testclient import TestClient
import pytest

from labshift.app import DEMO_COOKIE, create_app
from labshift.store import Store

ORIGIN = "https://demo.example.test"
ORIGIN_HEADER = {"origin": ORIGIN}


@pytest.fixture
def isolated_app(tmp_path, monkeypatch):
    monkeypatch.setenv("LABSHIFT_ALLOWED_HOSTS", "demo.example.test")
    monkeypatch.setenv("LABSHIFT_DEMO_SESSION_KEY", "test-session-secret-only-for-verification")
    monkeypatch.delenv("LABSHIFT_OPERATOR_KEY", raising=False)
    return create_app(db_path=tmp_path / "demo.db")


def open_session(client):
    response = client.get("/api/config")
    assert response.json()["demo_isolated"]
    assert response.json()["operator_required"] is False
    assert all(flag in response.headers["set-cookie"].lower() for flag in ("httponly", "secure", "samesite=strict"))
    assert client.get("/api/runs/current").status_code == 404


def new(client):
    response = client.post("/api/runs", headers=ORIGIN_HEADER, json={})
    assert response.status_code == 201, response.text
    return response.json()


def test_independent_sessions_keep_replays_and_history(isolated_app):
    with TestClient(isolated_app, base_url=ORIGIN) as first, TestClient(isolated_app, base_url=ORIGIN) as second:
        open_session(first)
        a = new(first)
        open_session(second)
        b = new(second)
        assert a["id"] != b["id"]
        path = f"/api/runs/{a['id']}"
        command = {"type": "cancel", "key": "cancel-once", "expected_epoch": a["epoch"]}
        changed = first.post(f"{path}/events", json=command, headers=ORIGIN_HEADER).json()
        assert changed["optimization"]["savings_kwh"] == 2.0
        assert first.post(f"{path}/events", json=command, headers=ORIGIN_HEADER).json()["change_id"] == changed["change_id"]
        assert second.get(path).status_code == 404
        assert second.get(f"{path}/history").status_code == 404
        assert second.post(f"{path}/events", json=command, headers=ORIGIN_HEADER).status_code == 404
        assert second.post(f"{path}/recompute", headers=ORIGIN_HEADER).status_code == 404
        decision = {"key": "approve", "expected_epoch": changed["epoch"], "decision": "approve",
                    "recommendation_id": changed["recommendation"]["id"]}
        assert second.post(f"{path}/decisions", json=decision, headers=ORIGIN_HEADER).status_code == 404
        assert new(first)["id"] != a["id"]
        assert second.get("/api/runs/current").json()["id"] == b["id"]
        assert first.get(f"{path}/history").status_code == 200


def test_session_identity_requires_its_cookie_and_same_origin(isolated_app):
    with TestClient(isolated_app, base_url=ORIGIN) as client:
        assert client.post("/api/runs", headers=ORIGIN_HEADER, json={}).status_code == 403
        assert client.get("/api/config", headers={"sec-fetch-site": "cross-site"}).status_code == 403
        open_session(client)
        session = client.cookies.get(DEMO_COOKIE)
        assert "set-cookie" not in client.get("/api/config").headers
        assert client.post("/api/runs", json={}).status_code == 403
        assert client.post("/api/runs", headers={"origin": "https://other.example.test"}, json={}).status_code == 403
        path = f"/api/runs/{new(client)['id']}"
        assert client.post(f"{path}/vision", headers=ORIGIN_HEADER, json={
            "room_id": "lab-a", "expected_epoch": 1, "key": "clip",
        }).status_code == 409
        with TestClient(isolated_app, base_url=ORIGIN, cookies={DEMO_COOKIE: f"{'0' * 32}.{session.split('.')[1]}"}) as altered:
            assert altered.get(path).status_code == 403
    with TestClient(isolated_app, base_url="http://demo.example.test") as insecure:
        assert insecure.get("/api/config").status_code == 403


def test_legacy_database_migrates_and_isolated_history_survives_restart(tmp_path, monkeypatch):
    path = tmp_path / "pre-isolation.db"
    with sqlite3.connect(path) as db:
        db.execute("CREATE TABLE runs(id TEXT PRIMARY KEY, epoch INTEGER NOT NULL, payload TEXT NOT NULL)")
    store = Store(path)
    store.initialize()
    legacy = store.create()
    monkeypatch.setenv("LABSHIFT_DEMO_SESSION_KEY", "test-stable-secret-for-local-restart")
    headers = {"origin": "http://testserver"}
    with TestClient(create_app(db_path=path)) as client:
        client.get("/api/config")
        run = client.post("/api/runs", json={}, headers=headers).json()
        assert client.get(f"/api/runs/{legacy['id']}").status_code == 404
        cookie = client.cookies.get(DEMO_COOKIE)
    with TestClient(create_app(db_path=path), cookies={DEMO_COOKIE: cookie}) as restarted:
        assert restarted.get("/api/runs/current").json()["id"] == run["id"]
    monkeypatch.delenv("LABSHIFT_DEMO_SESSION_KEY")
    with TestClient(create_app(db_path=path)) as local:
        assert local.get("/api/runs/current").json()["id"] == legacy["id"]
        assert local.get(f"/api/runs/{run['id']}").status_code == 404

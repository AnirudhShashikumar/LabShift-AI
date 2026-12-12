"""SQLite replay store adapted from MARTIAN's Store and resource command ledger.

Retains BEGIN IMMEDIATE serialization, scoped audit, receipts and readback.
Versioned run rows preserve history across resets. Long evaluation is outside
the writer transaction and publishes against the exact snapshot epoch.
"""

from contextlib import closing
from copy import deepcopy
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import sqlite3
from uuid import uuid4

from pydantic import ValidationError

from . import campus as campus_service
from .domain import Snapshot
from .operations import OperationsError
from .scenario import EVENT_TITLES, Event, apply_event, fixture, sources
from .workflow import evaluate, validate_approval, verification


@dataclass
class CommandError(Exception):
    status: int
    detail: str


@dataclass
class Store:
    path: Path

    def connection(self):
        db = sqlite3.connect(self.path, timeout=5)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        return db

    def initialize(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self.connection()) as db, db:
            db.execute("PRAGMA journal_mode=WAL")
            db.executescript("""
                CREATE TABLE IF NOT EXISTS runs (
                    id TEXT PRIMARY KEY, epoch INTEGER NOT NULL, payload TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS audit (
                    id INTEGER PRIMARY KEY, run TEXT NOT NULL REFERENCES runs(id),
                    entry TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS recommendations (
                    id TEXT PRIMARY KEY, run TEXT NOT NULL REFERENCES runs(id),
                    archive TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS receipts (
                    run TEXT NOT NULL REFERENCES runs(id), key TEXT NOT NULL,
                    digest TEXT NOT NULL, response TEXT NOT NULL, PRIMARY KEY(run,key)
                );
                CREATE INDEX IF NOT EXISTS audit_run ON audit(run,id);
                CREATE INDEX IF NOT EXISTS recommendation_run ON recommendations(run);
            """)
            db.execute("BEGIN IMMEDIATE")
            if "owner" not in {row["name"] for row in db.execute("PRAGMA table_info(runs)")}:
                db.execute("ALTER TABLE runs ADD COLUMN owner TEXT")
            db.execute("CREATE INDEX IF NOT EXISTS runs_owner ON runs(owner)")

    @staticmethod
    def _read(db, run_id):
        row = db.execute("SELECT payload FROM runs WHERE id = ?", (run_id,)).fetchone()
        if row is None:
            raise CommandError(404, "Run not found. Open or reset the scenario.")
        return json.loads(row["payload"])

    @staticmethod
    def _append(db, run_id, payload, stage, title, detail, *, kind=None, entity=None, source=None):
        entry = {"time": payload["as_of"], "epoch": payload["epoch"],
                 "stage": stage, "title": title, "detail": detail,
                 "event_type": kind or stage.lower(), "entity": entity or run_id,
                 "source": source or "LabShift replay"}
        db.execute("INSERT INTO audit (run,entry) VALUES (?,?)", (run_id, json.dumps(entry)))

    @staticmethod
    def _snapshot(payload):
        return Snapshot.model_validate({name: payload[name] for name in Snapshot.model_fields if name in payload})

    @staticmethod
    def _projection(db, run_id, payload):
        events = [{"id": row["id"], **json.loads(row["entry"])} for row in db.execute(
            "SELECT id,entry FROM audit WHERE run=? ORDER BY id", (run_id,)
        )]
        records = db.execute("SELECT archive FROM recommendations WHERE run=? ORDER BY rowid", (run_id,))
        history = [json.loads(row["archive"])["recommendation"] for row in records]
        campus = payload.get("campus") or campus_service.initial_campus()
        return {**payload, "id": run_id, "audit": events,
                "campus": campus_service.project_campus(Store._snapshot(payload), campus),
                "change_id": events[-1]["id"] if events else 0,
                "recommendation_history": history}

    @staticmethod
    def _archive(db, run_id, payload):
        recommendation = {**payload["recommendation"], "epoch": payload["epoch"]}
        prior = db.execute("SELECT archive FROM recommendations WHERE id=? AND run=?",
                           (recommendation["id"], run_id)).fetchone()
        record = json.loads(prior["archive"]) if prior else {
            "optimization": payload["optimization"], "validation": payload["validation"],
            "input_snapshot": Store._snapshot(payload).model_dump(mode="json"),
        }
        record["recommendation"] = recommendation
        if "outcome" in payload:
            record["outcome"] = payload["outcome"]
        db.execute(
            "INSERT INTO recommendations VALUES (?,?,?) "
            "ON CONFLICT(id) DO UPDATE SET archive=excluded.archive",
            (recommendation["id"], run_id, json.dumps(record)),
        )

    @staticmethod
    def _save(db, run_id, payload, expected_epoch):
        updated = db.execute("UPDATE runs SET epoch=?, payload=? WHERE id=? AND epoch=?",
                             (payload["epoch"], json.dumps(payload, allow_nan=False), run_id, expected_epoch))
        if updated.rowcount != 1:
            raise CommandError(409, "The run changed. Refresh the current decision.")

    def verify_owner(self, run_id, owner):
        with closing(self.connection()) as db:
            if db.execute("SELECT 1 FROM runs WHERE id=? AND owner IS ?", (run_id, owner)).fetchone() is None:
                raise CommandError(404, "Run not found. Open or reset the scenario.")

    def get(self, run_id=None, *, owner=None):
        with closing(self.connection()) as db:
            db.execute("BEGIN")
            if run_id is None:
                row = db.execute("SELECT id FROM runs WHERE owner IS ? ORDER BY rowid DESC LIMIT 1",
                                 (owner,)).fetchone()
                if row is None:
                    raise CommandError(404, "Create a scenario run to begin.")
                run_id = row["id"]
            return self._projection(db, run_id, self._read(db, run_id))

    def history(self, run_id):
        with closing(self.connection()) as db:
            self._read(db, run_id)
            records = db.execute("SELECT archive FROM recommendations WHERE run=? ORDER BY rowid", (run_id,))
            return [json.loads(row["archive"]) for row in records]

    def create(self, active_w=2400, scenario="standard", *, owner=None):
        snapshot = fixture(active_w, scenario)
        payload = evaluate(snapshot)
        payload["campus"] = campus_service.initial_campus()
        run_id = uuid4().hex
        with closing(self.connection()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            if owner is not None and db.execute("SELECT count(*) FROM runs WHERE owner=?", (owner,)).fetchone()[0] >= 20:
                raise CommandError(429, "This demo session has reached its 20-run limit.")
            db.execute("INSERT INTO runs (id,epoch,payload,owner) VALUES (?,?,?,?)",
                       (run_id, snapshot.epoch, json.dumps(payload), owner))
            self._append(db, run_id, payload, "Observe", "Scenario initialized", "Five versioned simulated inputs loaded.")
            self._archive(db, run_id, payload)
            self._log_evaluation(db, run_id, payload)
            return self._projection(db, run_id, self._read(db, run_id))

    def _log_evaluation(self, db, run_id, payload):
        optimization = payload["optimization"]
        forecast = payload["forecast"]
        self._append(db, run_id, payload, "Predict", "Current-plan forecast generated",
                     f"{forecast['model']} · {len(forecast['points'])} intervals · {forecast['source']}")
        self._append(db, run_id, payload, "Validate", "Schedule evaluated",
                     f"{optimization['status']} · {optimization['baseline_kwh']:.2f} kWh current · "
                     f"{optimization['optimized_kwh']:.2f} kWh proposed")
        advice = payload["recommendation"]
        self._append(db, run_id, payload, "Decide", f"{advice['status'].title()} · {advice['id'][:8]}",
                     advice["reason"])

    @staticmethod
    def _digest(command):
        return hashlib.sha256(json.dumps(command, sort_keys=True).encode()).hexdigest()

    @staticmethod
    def _receipt(db, run_id, key, digest):
        row = db.execute("SELECT digest,response FROM receipts WHERE run=? AND key=?", (run_id, key)).fetchone()
        if row is None:
            return None
        if row["digest"] != digest:
            raise CommandError(409, "This retry key belongs to a different command.")
        return json.loads(row["response"])

    @staticmethod
    def _save_receipt(db, run_id, key, digest, result):
        db.execute("INSERT INTO receipts VALUES (?,?,?,?)", (run_id, key, digest, json.dumps(result)))

    def _preflight(self, db, run_id, key, digest, epoch, payload):
        previous = self._receipt(db, run_id, key, digest)
        if previous is not None:
            return previous
        if epoch != payload["epoch"]:
            denied = {"status": 409, "reason": "This version is stale. Reload the current decision."}
            self._append(db, run_id, payload, "Guard", "Stale command rejected", denied["reason"])
            self._save_receipt(db, run_id, key, digest, denied)
            return denied
        return None

    @staticmethod
    def _return_receipt(response):
        if response["status"] != 200:
            raise CommandError(response["status"], response["reason"])

    def event(self, run_id, kind, key, expected_epoch):
        command = {"type": str(kind), "expected_epoch": expected_epoch}
        digest = self._digest(command)
        update = None
        with closing(self.connection()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            current = self._read(db, run_id)
            receipt = self._preflight(db, run_id, key, digest, expected_epoch, current)
            if receipt is None:
                if kind == Event.OBSERVE_OUTCOME:
                    receipt = self._observe(db, run_id, current)
                else:
                    snapshot = self._snapshot(current)
                    update = apply_event(snapshot, kind)
                    self._pending(db, run_id, current, update, EVENT_TITLES[kind])
                    receipt = {"status": 200}
                self._save_receipt(db, run_id, key, digest, receipt)
        self._return_receipt(receipt)
        if update is not None:
            return self.publish(run_id, update)
        return self.get(run_id)

    def import_inputs(self, run_id, key, expected_epoch, snapshot):
        """Replace input feeds within the same site and fixed evaluation scope."""
        digest = self._digest({"inputs": snapshot.model_dump(mode="json"), "expected_epoch": expected_epoch})
        update = None
        with closing(self.connection()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            current = self._read(db, run_id)
            receipt = self._preflight(db, run_id, key, digest, expected_epoch, current)
            if receipt is None:
                prior = self._snapshot(current)
                old_versions = {b.id: b for b in prior.bookings}
                new_versions = {b.id: b for b in snapshot.bookings}
                regressed = (
                    not old_versions.keys() <= new_versions.keys()
                    or any(
                        booking.revision < old_versions[booking.id].revision
                        or (booking.revision == old_versions[booking.id].revision
                            and booking != old_versions[booking.id])
                        for booking in snapshot.bookings if booking.id in old_versions
                    )
                )
                shifted_scope = (
                    snapshot.start != prior.start or snapshot.end != prior.end
                    or snapshot.comparison_groups != prior.comparison_groups
                    or snapshot.variant != prior.variant
                    or snapshot.max_startups_per_slot != prior.max_startups_per_slot
                    or {g.id: g.room_id for g in snapshot.groups} != {g.id: g.room_id for g in prior.groups}
                )
                if shifted_scope or snapshot.as_of < prior.as_of or regressed:
                    receipt = {"status": 409, "reason": "Inputs change the run scope or regress a booking or source revision."}
                    self._append(db, run_id, current, "Guard", "Input batch rejected", receipt["reason"])
                else:
                    mapped = {reading.group_id for reading in snapshot.meter_readings}
                    update = snapshot.model_copy(update={
                        "epoch": prior.epoch + 1,
                        "meter_valid": snapshot.meter_valid and set(snapshot.comparison_groups) <= mapped,
                        "weather_valid": snapshot.weather_valid and bool(snapshot.weather),
                    })
                    self._pending(db, run_id, current, update, "Validated input batch imported")
                    receipt = {"status": 200}
                self._save_receipt(db, run_id, key, digest, receipt)
        self._return_receipt(receipt)
        return self.publish(run_id, update) if update is not None else self.get(run_id)

    def _operation_digest(self, action, data, expected_epoch):
        return self._digest({"action": action, "data": data, "expected_epoch": expected_epoch})

    def operation_receipt(self, run_id, action, data, key, expected_epoch):
        """Check a completed operation before repeating optional inference."""
        digest = self._operation_digest(action, data, expected_epoch)
        with closing(self.connection()) as db:
            receipt = self._receipt(db, run_id, key, digest)
        if receipt is not None:
            self._return_receipt(receipt)
            return self.get(run_id)
        return None

    def operations(self, run_id, action, data, key, expected_epoch, *, clip=None):
        digest = self._operation_digest(action, data, expected_epoch)
        update = None
        with closing(self.connection()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            current = self._read(db, run_id)
            receipt = self._preflight(db, run_id, key, digest, expected_epoch, current)
            if receipt is None:
                campus = deepcopy(current.get("campus") or campus_service.initial_campus())
                try:
                    snapshot = self._snapshot(current)
                    if clip is not None:
                        change = campus_service.clip_observation(snapshot, campus, data["room_id"], clip)
                    else:
                        change = campus_service.command(
                            snapshot, campus, action, data,
                            approved=current["recommendation"]["status"] == "approved",
                        )
                except (OperationsError, ValidationError) as error:
                    reason = error.errors()[0]["msg"] if isinstance(error, ValidationError) else str(error)
                    receipt = {"status": 422, "reason": reason}
                else:
                    info = {"kind": action, "entity": str(change.entity), "source": change.source}
                    if change.verification:
                        updated = change.snapshot.model_copy(update={"epoch": current["epoch"]})
                        current.update(updated.model_dump(mode="json"))
                        current["sources"] = sources(updated)
                        current["outcome"] = campus_service.meter_verification(
                            updated, current["optimization"]["baseline_kwh"],
                        )
                        self._archive(db, run_id, current)
                    if change.snapshot is not None and not change.verification:
                        update = change.snapshot
                        self._pending(db, run_id, current, update, change.title, campus=campus,
                                      detail=change.detail, info=info)
                    else:
                        current["campus"] = campus
                        self._save(db, run_id, current, expected_epoch)
                        self._append(db, run_id, current, "Verify" if change.verification else "Operate",
                                     change.title, change.detail, **info)
                    receipt = {"status": 200}
                self._save_receipt(db, run_id, key, digest, receipt)
        self._return_receipt(receipt)
        return self.publish(run_id, update) if update is not None else self.get(run_id)

    def _pending(self, db, run_id, previous, snapshot, title, *, campus=None, detail=None, info=None):
        old = previous["recommendation"]
        if old["status"] in {"review", "approved"}:
            invalidated = {**old, "status": "invalidated", "can_approve": False}
            self._archive(db, run_id, {**previous, "recommendation": invalidated})
        interim = {**previous, **snapshot.model_dump(mode="json"), "sources": sources(snapshot),
                   "recommendation": {"id": uuid4().hex, "status": "pending", "can_approve": False,
                                      "reason": "Inputs changed. Rechecking energy and service constraints."}}
        if campus is not None:
            interim["campus"] = campus
        interim.pop("outcome", None)
        self._save(db, run_id, interim, previous["epoch"])
        self._append(db, run_id, interim, "Observe", title,
                     f"{detail + ' ' if detail else ''}Input snapshot {snapshot.epoch} committed.", **(info or {}))
        if old["status"] in {"review", "approved"}:
            self._append(db, run_id, interim, "Invalidate", f"Advisory {old['id'][:8]} invalidated",
                         "Prior version preserved in history. Approval requires the current validated advisory.")

    def publish(self, run_id, snapshot):
        payload = evaluate(snapshot)
        with closing(self.connection()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            current = self._read(db, run_id)
            if current["epoch"] != snapshot.epoch or current["recommendation"]["status"] != "pending":
                return self._projection(db, run_id, current)
            payload["campus"] = current.get("campus") or campus_service.initial_campus()
            self._save(db, run_id, payload, snapshot.epoch)
            self._archive(db, run_id, payload)
            self._log_evaluation(db, run_id, payload)
            return self._projection(db, run_id, self._read(db, run_id))

    def refresh_pending(self, run_id):
        with closing(self.connection()) as db:
            current = self._read(db, run_id)
        if current["recommendation"]["status"] == "pending":
            return self.publish(run_id, self._snapshot(current))
        return self.get(run_id)

    def _observe(self, db, run_id, payload):
        if payload["recommendation"]["status"] != "approved":
            reason = "A current approved advisory is required before simulated verification."
            self._append(db, run_id, payload, "Guard", "Verification deferred", reason)
            return {"status": 409, "reason": reason}
        if "outcome" in payload:
            return {"status": 200}
        payload["outcome"] = verification(payload)
        snapshot = self._snapshot(payload)
        payload["as_of"] = max(snapshot.as_of, snapshot.end).isoformat()
        payload["outcome"]["observed_at"] = payload["as_of"]
        self._save(db, run_id, payload, payload["epoch"])
        self._archive(db, run_id, payload)
        self._append(db, run_id, payload, "Verify", "Simulated meter readback",
                     f"{payload['outcome']['observed_kwh']:.2f} kWh observed in this simulated branch.")
        return {"status": 200}

    def decide(self, run_id, decision, recommendation_id, key, expected_epoch):
        digest = self._digest({"decision": decision, "recommendation_id": recommendation_id,
                               "expected_epoch": expected_epoch})
        with closing(self.connection()) as db, db:
            db.execute("BEGIN IMMEDIATE")
            current = self._read(db, run_id)
            receipt = self._preflight(db, run_id, key, digest, expected_epoch, current)
            if receipt is None:
                recommendation = current["recommendation"]
                reason = None
                if recommendation["id"] != recommendation_id or recommendation["status"] != "review":
                    reason = "This advisory is no longer available for review."
                elif decision == "approve":
                    reason = validate_approval(self._snapshot(current), current)
                if reason:
                    receipt = {"status": 409, "reason": reason}
                    self._append(db, run_id, current, "Guard", "Decision rejected", reason)
                else:
                    approved = decision == "approve"
                    recommendation.update(
                        status="approved" if approved else "declined",
                        reason=("Vacancy and service checks passed at the standby start. "
                                "Facilities recorded an advisory approval." if approved else
                                "Facilities declined the standby advisory. Keep the current plan."),
                        can_approve=False,
                    )
                    self._save(db, run_id, current, current["epoch"])
                    self._archive(db, run_id, current)
                    self._append(db, run_id, current, "Review", "Advisory " + recommendation["status"],
                                 "Facilities operator recorded the review. Equipment control stays external.")
                    receipt = {"status": 200}
                self._save_receipt(db, run_id, key, digest, receipt)
        self._return_receipt(receipt)
        return self.get(run_id)

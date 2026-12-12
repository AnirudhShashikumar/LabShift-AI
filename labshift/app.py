"""FastAPI/static operator console derived from MARTIAN's application layout."""

from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from hmac import compare_digest
import json
import os
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .domain import Scenario, Snapshot
from .impact import assumptions
from .scenario import Event, TARIFF_INR
from .store import CommandError, Store

PACKAGE = Path(__file__).resolve().parent
PROJECT = PACKAGE.parent
STATIC = PACKAGE / "static"


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Reset(Input):
    active_w: int = Field(default=2400, ge=400, le=20_000)
    scenario: Scenario = "standard"


class Command(Input):
    key: str = Field(min_length=1, max_length=100, pattern=r"^[A-Za-z0-9_-]+$")
    expected_epoch: int = Field(ge=1)


class EventCommand(Command):
    type: Event


class DecisionCommand(Command):
    decision: Literal["approve", "decline"]
    recommendation_id: str = Field(pattern=r"^[a-f0-9]{32}$")


class InputCommand(Command):
    snapshot: Snapshot


class OperationCommand(Command):
    action: str = Field(pattern=r"^[a-z_]{1,40}$")
    data: dict[str, object] = Field(default_factory=dict, max_length=16)


class ClipCommand(Command):
    room_id: Literal["lab-a", "lab-b"]


def _evidence(filename):
    path = PROJECT / "evidence" / filename
    if not path.is_file():
        return {"status": "pending", "reason": "No executed benchmark is present for this evidence lane."}
    return {"status": "executed", **json.loads(path.read_text(encoding="utf-8"))}


def create_app(*, db_path: str | Path | None = None):
    local_hosts = ("localhost", "127.0.0.1", "[::1]", "testserver")
    hosts = tuple(value.strip() for value in os.getenv("LABSHIFT_ALLOWED_HOSTS", "").split(",") if value.strip())
    operator_key = os.environ.get("LABSHIFT_OPERATOR_KEY", "")
    authorized_clip = os.environ.get("LABSHIFT_AUTHORIZED_OCCUPANCY_CLIP")
    if set(hosts) - set(local_hosts) and len(operator_key) < 24:
        raise RuntimeError("A scoped operator key of at least 24 characters is required for remote hosting.")
    store = Store(Path(db_path or os.getenv("LABSHIFT_DB_PATH", str(PROJECT / ".labshift" / "state.sqlite3"))))

    @asynccontextmanager
    async def lifespan(_app):
        store.initialize()
        yield

    application = FastAPI(title="LabShift Energy", version="1.1.0", lifespan=lifespan,
                          docs_url=None, redoc_url=None, openapi_url=None)
    application.add_middleware(TrustedHostMiddleware, allowed_hosts=list(hosts or local_hosts))
    application.mount("/static", StaticFiles(directory=STATIC), name="static")

    @application.middleware("http")
    async def security_headers(request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "same-origin"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; connect-src 'self'; img-src 'self' data:; "
            "style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"
        )
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @application.exception_handler(CommandError)
    def command_failure(_request, error):
        return JSONResponse({"detail": error.detail}, status_code=error.status)

    def require_operator(request: Request):
        # Adapted from MARTIAN prototype/resource_api.py same-origin guard.
        origin = request.headers.get("origin")
        fetch_site = request.headers.get("sec-fetch-site")
        if fetch_site not in {None, "same-origin"} or (
            origin and origin != f"{request.url.scheme}://{request.url.netloc}"
        ):
            raise HTTPException(status_code=403, detail="Use the LabShift operator console on this origin.")
        if operator_key and not compare_digest(request.headers.get("x-operator-key", "").encode(), operator_key.encode()):
            raise HTTPException(status_code=403, detail="Operator authorization is required for this action.")

    @application.get("/")
    def page():
        return FileResponse(STATIC / "index.html")

    @application.get("/healthz")
    def live():
        return {"status": "ok", "application": "LabShift Energy"}

    @application.get("/api/config")
    def config():
        return {"operator_required": bool(operator_key), "vision_configured": bool(authorized_clip)}

    @application.get("/readyz")
    def ready():
        from contextlib import closing

        with closing(store.connection()) as db:
            db.execute("SELECT count(*) FROM runs").fetchone()
        return {"status": "ready", "scope": "simulated campus", "storage": "sqlite-wal"}

    @application.get("/api/evidence")
    def evidence():
        return {
            "forecast_benchmark": _evidence("forecast_benchmark.json"),
            "forecast_review": _evidence("forecast_review.json"),
            "policy_benchmark": _evidence("policy_benchmark.json"),
            "operational_benchmark": _evidence("operational_benchmark.json"),
            "optimization_benchmark": _evidence("optimization_mission06.json"),
            "release_tests": _evidence("release_tests_mission06.json"),
            "impact_assumptions": assumptions(),
            "accounting": {
                "scope": "Eligible workstation group over a matched operating window",
                "tariff_inr_per_kwh": TARIFF_INR,
                "tariff_source": "Illustrative assumption. Verify the tariff and interval boundary in a pilot.",
            },
            "readiness": {"data": "Isolated simulated campus and separate observed external benchmark",
                          "control": "Human-reviewed advisory"},
        }

    @application.get("/api/runs/current")
    def current_run():
        return store.get()

    @application.post("/api/runs", status_code=201)
    def new_run(command: Reset, request: Request):
        require_operator(request)
        return store.create(command.active_w, command.scenario)

    @application.get("/api/runs/{run_id}")
    def read_run(run_id: str):
        return store.get(run_id)

    @application.get("/api/runs/{run_id}/history")
    def history(run_id: str):
        return {"run_id": run_id, "recommendations": store.history(run_id)}

    @application.post("/api/runs/{run_id}/events")
    def add_event(run_id: str, command: EventCommand, request: Request):
        require_operator(request)
        return store.event(run_id, command.type, command.key, command.expected_epoch)

    @application.post("/api/runs/{run_id}/inputs")
    def import_inputs(run_id: str, command: InputCommand, request: Request):
        require_operator(request)
        return store.import_inputs(run_id, command.key, command.expected_epoch, command.snapshot)

    @application.post("/api/runs/{run_id}/operations")
    def campus_operation(run_id: str, command: OperationCommand, request: Request):
        require_operator(request)
        return store.operations(run_id, command.action, command.data, command.key, command.expected_epoch)

    @application.get("/api/vision/status")
    def vision_status():
        return {"configured": bool(authorized_clip), "mode": "local clip", "live_camera": False}

    @application.post("/api/runs/{run_id}/vision")
    def vision_replay(run_id: str, command: ClipCommand, request: Request):
        from .vision_replay import analyze_clip

        require_operator(request)
        if not authorized_clip:
            raise HTTPException(409, "No authorized recording is configured on this server.")
        data = {"room_id": command.room_id}
        receipt = store.operation_receipt(run_id, "vision_clip", data, command.key, command.expected_epoch)
        if receipt is not None:
            return receipt
        current = store.get(run_id)
        if current["epoch"] != command.expected_epoch:
            raise HTTPException(409, "This version is stale. Reload the current decision.")
        start = datetime.fromisoformat(current["as_of"]) + timedelta(seconds=1)
        try:
            replay = analyze_clip(Path(authorized_clip), started_at=start.isoformat(),
                                  authorized=True, max_samples=8)
        except (RuntimeError, ValueError) as error:
            raise HTTPException(503, str(error)) from error
        return store.operations(run_id, "vision_clip", data, command.key,
                                command.expected_epoch, clip=replay)

    @application.post("/api/runs/{run_id}/recompute")
    def recompute(run_id: str, request: Request):
        require_operator(request)
        return store.refresh_pending(run_id)

    @application.post("/api/runs/{run_id}/decisions")
    def decide(run_id: str, command: DecisionCommand, request: Request):
        require_operator(request)
        return store.decide(run_id, command.decision, command.recommendation_id,
                            command.key, command.expected_epoch)

    return application


app = create_app()

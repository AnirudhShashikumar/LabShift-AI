"""Exercise a disposable LabShift deployment over HTTP."""

import argparse
from datetime import datetime, timedelta
from http.cookiejar import CookieJar, MozillaCookieJar
import json
import os
from pathlib import Path
from statistics import median
from time import perf_counter
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import HTTPCookieProcessor, Request, build_opener
from uuid import uuid4


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


class DemoClient:
    def __init__(self, base_url, cookie_path=None):
        self.url = base_url.rstrip("/")
        origin = urlsplit(self.url)
        self.headers = {"Origin": f"{origin.scheme}://{origin.netloc}"}
        self.operator_key = os.getenv("LABSHIFT_OPERATOR_KEY")
        if self.operator_key and origin.hostname not in {"localhost", "127.0.0.1", "::1"}:
            require(origin.scheme == "https", "Use HTTPS when sending the operator key to a remote instance.")
        self.cookies = MozillaCookieJar(cookie_path) if cookie_path else CookieJar()
        if cookie_path and Path(cookie_path).is_file():
            self.cookies.load(ignore_discard=True)
        self.opener = build_opener(HTTPCookieProcessor(self.cookies))
        self.durations = {}

    def request(self, path, data=None, *, status=200, decode=True):
        headers = self.headers.copy()
        if data is not None:
            headers["Content-Type"] = "application/json"
        body = json.dumps(data).encode() if data is not None else None
        request = Request(self.url + path, data=body, headers=headers)
        if data is not None and self.operator_key:
            request.add_unredirected_header("X-Operator-Key", self.operator_key)
        started = perf_counter()
        try:
            response = self.opener.open(request, timeout=15)
        except HTTPError as error:
            response = error
        with response:
            require(response.status == status,
                    f"{path} returned HTTP {response.status}. Expected {status}.")
            result = json.load(response) if decode else response.read()
        parts = path.split("/")
        if len(parts) > 3 and parts[1:3] == ["api", "runs"]:
            if len(parts[3]) == 32:
                parts[3] = "{run_id}"
        key = f"{request.get_method()} {'/'.join(parts)} [{status}]"
        self.durations.setdefault(key, []).append((perf_counter() - started) * 1000)
        return result

    def timing_summary(self):
        return {
            route: {"requests": len(durations), "median_ms": round(median(durations), 2),
                    "max_ms": round(max(durations), 2)}
            for route, durations in self.durations.items()
        }

    def change(self, run, endpoint, data, *, status=200):
        payload = {**data, "expected_epoch": run["epoch"], "key": uuid4().hex}
        return self.request(f"/api/runs/{run['id']}/{endpoint}", payload, status=status)

    def verify_saved_run(self, run_id):
        run = self.request(f"/api/runs/{run_id}")
        require(run["recommendation"]["status"] == "hold", "The replacement run did not persist in Hold.")
        history = self.request(f"/api/runs/{run_id}/history")["recommendations"]
        require(any(entry["recommendation"]["status"] == "invalidated" for entry in history),
                "The invalidated advisory did not persist.")

    def run_demo(self):
        first = self.request("/api/runs", {}, status=201)
        require(first["recommendation"]["status"] == "hold", "An active class must preserve service.")
        require(len(first["forecast"]["points"]) == 96, "The 24-hour forecast is incomplete.")
        cancelled = self.change(first, "operations", {"action": "booking_cancel", "data": {"id": "lab-a-1400"}})
        optimization = cancelled["optimization"]
        require(optimization["status"] == "OPTIMAL", "CP-SAT did not certify the canonical result.")
        require(tuple(optimization[name] for name in ("baseline_kwh", "optimized_kwh", "savings_kwh"))
                == (3.6, 1.6, 2.0), "Canonical practice run produced a different energy comparison.")
        require(cancelled["validation"]["passed"], "The independent service check rejected the plan.")
        fresh = self.change(cancelled, "events", {"type": "confirm_vacancy"})
        approval = {"decision": "approve", "recommendation_id": fresh["recommendation"]["id"]}
        approved = self.change(fresh, "decisions", approval)
        require(approved["recommendation"]["status"] == "approved", "The fresh advisory did not approve.")

        start = datetime.fromisoformat(approved["start"])
        end = start + timedelta(hours=1)
        requested = self.change(approved, "operations", {"action": "lab_request", "data": {
            "room_id": "lab-a", "start": start.isoformat(), "end": end.isoformat(), "attendees": 12,
        }})
        record = requested["campus"]["labs"]["requests"][-1]
        option = next(option for option in record["options"]
                      if option["room_id"] == "lab-a" and datetime.fromisoformat(option["start"]) == start)
        replaced = self.change(requested, "operations", {"action": "lab_review", "data": {
            "id": record["id"], "version": record["version"], "option_id": option["id"], "decision": "approve",
        }})
        require(replaced["recommendation"]["status"] == "hold", "The approved replacement did not trigger Hold.")
        self.change(fresh, "decisions", approval, status=409)
        reset = self.request("/api/runs", {}, status=201)
        require(reset["id"] != first["id"] and reset["epoch"] == first["epoch"],
                "Reset did not initialize a new replay.")
        self.verify_saved_run(first["id"])
        return {"base_kwh": 3.6, "proposed_kwh": 1.6, "replacement": "hold",
                "forecast_method": first["forecast"]["model"], "saved_run_id": first["id"], "reset_run_id": reset["id"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8788", help="URL of the disposable demo instance")
    parser.add_argument("--verify-existing", metavar="RUN_ID", help="Check saved history after restart without mutating it")
    parser.add_argument("--cookie-jar", help="Private cookie file to retain the same isolated session after restart")
    parser.add_argument("--timings", action="store_true", help="Report end-to-end HTTP timings per route and status")
    args = parser.parse_args()
    client = DemoClient(args.url, args.cookie_jar)
    require(client.request("/healthz")["status"] == "ok", "Liveness probe failed.")
    require(client.request("/readyz")["storage"] == "sqlite-wal", "Storage readiness probe failed.")
    require(b"LabShift" in client.request("/", decode=False), "The operator console is missing.")
    require(b"fetch" in client.request("/static/app.js", decode=False), "The console bundle is missing.")
    config = client.request("/api/config")
    if args.cookie_jar:
        client.cookies.save(ignore_discard=True)
    if args.verify_existing:
        client.verify_saved_run(args.verify_existing)
        result = {"persisted_run_id": args.verify_existing}
    else:
        result = client.run_demo()
        if config.get("demo_isolated"):
            other = DemoClient(args.url)
            other.request("/api/config")
            other.request(f"/api/runs/{result['saved_run_id']}/history", status=404)
            other_run = other.request("/api/runs", {}, status=201)
            other.change({"id": result["saved_run_id"], "epoch": 1}, "events", {"type": "cancel"}, status=404)
            require(other_run["id"] != result["reset_run_id"], "Independent sessions shared a run.")
            require(client.request("/api/runs/current")["id"] == result["reset_run_id"],
                    "The other session changed the active run.")
            result["session_isolation"] = "passed"
    if args.timings:
        result["http_timings"] = client.timing_summary()
    print(json.dumps({"status": "passed", **result}))


if __name__ == "__main__":
    main()

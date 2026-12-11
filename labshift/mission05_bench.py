"""Exercise cross-module decisions through the real FastAPI and SQLite stack."""

import argparse
from collections import defaultdict
from datetime import UTC, datetime
import json
from math import ceil
from pathlib import Path
import platform
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter

from fastapi.testclient import TestClient

from .app import create_app
from .scenario import when


def run(repetitions):
    samples = defaultdict(list)
    with TemporaryDirectory() as root, TestClient(create_app(db_path=Path(root) / "replay.sqlite")) as client:
        for index in range(repetitions):
            def post(label, path, body, expected=200):
                start = perf_counter()
                response = client.post(path, json=body)
                elapsed = (perf_counter() - start) * 1_000
                assert response.status_code == expected, response.text
                samples[label].append(elapsed)
                return response.json()

            def act(label, state, kind, data):
                return post(label, f"/api/runs/{state['id']}/operations", {
                    "action": kind, "data": data, "key": f"{kind}-{state['change_id']}",
                    "expected_epoch": state["epoch"],
                })

            run = post("Reset workspace", "/api/runs", {}, expected=201)
            offered = act("Timetable cancellation", run, "booking_cancel", {"id": "lab-a-1400"})
            assert offered["optimization"]["savings_kwh"] == 2
            presence = act("Occupancy-to-Hold", offered, "occupancy_sample", {"room_id": "lab-a", "count": 1})
            assert presence["recommendation"]["status"] == "hold"
            for _ in range(3):
                presence = act("Vacancy sampling", presence, "occupancy_sample", {"room_id": "lab-a", "count": 0})
            assert presence["recommendation"]["status"] == "review"

            parked = act("Contextual mobility entry", presence, "vehicle_entry", {"kind": "Car"})
            assert parked["epoch"] == presence["epoch"]
            request = act("Lab allocation request", parked, "lab_request", {
                "room_id": "lab-a", "attendees": 12,
                "start": when(14).isoformat(), "end": when(15).isoformat(),
            })
            item = request["campus"]["labs"]["requests"][-1]
            choice = next(row for row in item["options"] if row["room_id"] == "lab-a")
            replacement = act("Allocation approval to Hold", request, "lab_review", {
                "id": item["id"], "version": item["version"], "decision": "approve", "option_id": choice["id"],
            })
            assert replacement["recommendation"]["status"] == "hold"
            post("Stale approval guard", f"/api/runs/{run['id']}/decisions", {
                "decision": "approve", "recommendation_id": offered["recommendation"]["id"],
                "expected_epoch": offered["epoch"], "key": f"old-{index}",
            }, expected=409)
            dual = post("Reset two-lab scenario", "/api/runs", {"scenario": "multi-room"}, expected=201)
            dual = post("Two-lab coordinated solve", f"/api/runs/{dual['id']}/events", {
                "type": "cancel", "expected_epoch": dual["epoch"], "key": f"multi-{index}",
            })
            assert dual["validation"]["passed"] and dual["optimization"]["savings_kwh"] == 2.975

    rows = [
        {"case": title, "samples": len(values), "median_ms": round(median(values), 2),
         "p95_ms": round(sorted(values)[ceil(0.95 * len(values)) - 1], 2), "result": "Passed"}
        for title, values in samples.items()
    ]
    return {
        "status": "executed", "executed_at": datetime.now(UTC).isoformat(),
        "source": "Local in-process HTTP via FastAPI TestClient and a temporary SQLite WAL database.",
        "platform": f"{platform.system()} {platform.machine()}",
        "scope": "Synthetic cases, local runtime. Includes first-use model availability/cache costs. No network latency.",
        "repetitions": repetitions, "rows": rows,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repeat", type=int, choices=range(1, 21), metavar="1–20", default=5)
    parser.add_argument("--out", type=Path, default=Path("evidence/operational_benchmark.json"))
    args = parser.parse_args()
    result = run(args.repeat)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Verified {len(result['rows'])} cross-module cases over {result['repetitions']} repetitions.")

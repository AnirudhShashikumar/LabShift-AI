"""Replay frozen policy cases and record measured results for the Evidence view."""

from datetime import UTC, datetime
import argparse
import json
from pathlib import Path
import platform

import ortools

from .domain import Snapshot
from .engine import solve
from .policy_benchmark import compare_policies
from .scenario import Event, apply_event, fixture
from .validator import validate


def run():
    normal = fixture()
    cancelled = apply_event(normal, Event.CANCEL)
    efficient = Snapshot.model_validate({
        **cancelled.model_dump(),
        "groups": [
            {**group.model_dump(), "standby_w": group.active_w}
            if group.controllable else group.model_dump() for group in cancelled.groups
        ],
    })
    cases = {
        "Normal class": normal,
        "Cancelled class": cancelled,
        "Replacement booking": apply_event(cancelled, Event.REBOOK),
        "Unexpected occupancy": apply_event(cancelled, Event.OCCUPANCY),
        "Stale occupancy": apply_event(cancelled, Event.STALE),
        "Protected workload": apply_event(cancelled, Event.PROTECT),
        "Unavailable meter map": apply_event(cancelled, Event.METER_GAP),
        "Efficient baseline": efficient,
        "Altered 2.0 kW draw": apply_event(fixture(active_w=2000), Event.CANCEL),
        "Two labs · shared startup circuit": apply_event(fixture(variant="multi-room"), Event.CANCEL),
    }
    outputs = []
    for name, snapshot in cases.items():
        solved = solve(snapshot)
        for result in compare_policies(snapshot, solved):
            outputs.append({**result, "scenario": name,
                            "duration_ms": solved["duration_ms"] if result["policy"] == "CP-SAT" else None})
    forged = solve(cancelled)["plan"]
    forged["lab-a-workstations"][-1] = "standby"
    check = validate(cancelled, forged, epoch=cancelled.epoch)
    return {
        "status": "executed",
        "source": "Deterministic Teaching Lab fixtures. Modeled equipment power and durations.",
        "executed_at": datetime.now(UTC).isoformat(), "schema_version": 1,
        "platform": f"{platform.system()} {platform.machine()}", "ortools": ortools.__version__,
        "scenario_count": len(cases), "rows": outputs,
        "independent_invalid_plan_rejected": not check["passed"],
        "invalid_plan_reasons": check["reasons"],
        "canonical_tie": "Guarded timetable and occupancy rules tie CP-SAT on the cancellation.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("evidence/policy_benchmark.json"))
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    output = run()
    args.out.write_text(json.dumps(output, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Wrote {len(output['rows'])} policy comparisons to {args.out}")


if __name__ == "__main__":
    main()

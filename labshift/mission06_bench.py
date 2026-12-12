"""Execute the coordinated-demand policy comparison and forecast ablation."""

from datetime import UTC, datetime
from itertools import combinations
from pathlib import Path
from time import perf_counter
import argparse
import json
import platform

from .demand import schedule_demand
from .engine import ACTIVE, STANDBY, WATT_MINUTES_PER_KWH, baseline_schedule, energy_wmin, slot_starts, solve
from .policy_benchmark import compare_policies
from .scenario import Event, apply_event, fixture, when
from .validator import validate
from .workflow import evaluate

SERVICE_CHECKS = {"BOOKING_SERVICE", "OCCUPANCY", "WORKLOAD"}


def _greedy_blocks(snapshot, background):
    """Choose the best feasible single contiguous standby edit until no gain remains."""
    plan = baseline_schedule(snapshot)
    starts = slot_starts(snapshot)
    scope = snapshot.comparison_groups
    windows = list(combinations(range(len(starts) + 1), 2))

    def score(candidate):
        return energy_wmin(snapshot, candidate), max(schedule_demand(snapshot, candidate, background))

    while True:
        best_plan = plan
        best_score = score(plan)
        for group_id in scope:
            for first, last in windows:
                if starts[first] < snapshot.as_of or ACTIVE not in plan[group_id][first:last]:
                    continue
                trial_modes = list(plan[group_id])
                trial_modes[first:last] = [STANDBY] * (last - first)
                trial = {**plan, group_id: trial_modes}
                trial_score = score(trial)
                if trial_score < best_score and validate(snapshot, trial)["passed"]:
                    best_plan, best_score = trial, trial_score
        if best_plan is plan:
            return plan
        plan = best_plan


def _metrics(snapshot, schedule, background):
    checks = validate(snapshot, schedule)["checks"] if schedule is not None else None
    return {
        "feasible": bool(checks and all(check["passed"] for check in checks)),
        "peak_kw": max(schedule_demand(snapshot, schedule, background)) / 1000 if schedule is not None else None,
        "service_violations": sum(not check["passed"] for check in checks if check["code"] in SERVICE_CHECKS)
        if checks is not None else None,
        "constraint_violations": sum(not check["passed"] for check in checks) if checks is not None else None,
    }


def _ablation(snapshot, optimized, background):
    blind = solve(snapshot)
    with_forecast = optimized["plan"]
    without_forecast = blind["plan"]
    return {
        "forecast_peak_kw": _metrics(snapshot, with_forecast, background)["peak_kw"],
        "equipment_only_peak_kw": _metrics(snapshot, without_forecast, background)["peak_kw"],
        "forecast_plan_kwh": optimized["optimized_kwh"],
        "equipment_only_plan_kwh": blind["optimized_kwh"],
        "forecast_status": optimized["status"],
        "equipment_only_status": blind["status"],
        "schedule_changed": with_forecast != without_forecast,
        "interpretation": "Both plans use the same service constraints and are scored on the same full demand profile."
                          if with_forecast != without_forecast else
                          "Both runs selected the same schedule. Forecast input changed the peak objective but did not change this fixture's best plan.",
    }


def _demand_sensitivity(snapshot):
    """Isolate forecast sensitivity when two cohorts share a readiness deadline."""
    snapshot = snapshot.model_copy(update={
        "groups": tuple(group.model_copy(update={"startup_wmin": 7_500})
                        if group.id == "lab-b-workstations" else group for group in snapshot.groups),
        "workloads": (snapshot.workloads[0].model_copy(update={"start": when(16), "end": when(16, 15)}),),
    })
    blind = solve(snapshot)
    rows = []
    for extra_w in range(0, 3_001, 600):
        background = (300,) * 7 + (300 + extra_w, 300, 300)
        informed = solve(snapshot, background_w=background)
        rows.append({
            "additional_1545_kw": extra_w / 1000,
            "forecast_peak_kw": _metrics(snapshot, informed["plan"], background)["peak_kw"],
            "equipment_only_peak_kw": _metrics(snapshot, blind["plan"], background)["peak_kw"],
            "energy_kwh": informed["optimized_kwh"],
            "matched_energy": informed["optimized_kwh"] == blind["optimized_kwh"],
            "schedule_changed": informed["plan"] != blind["plan"],
            "validated": validate(snapshot, informed["plan"])["passed"] and validate(snapshot, blind["plan"])["passed"],
        })
    return {
        "scope": "Sensitivity replay with a common 16:00 readiness deadline. "
                 "Apply the same illustrative 15:45 noncontrolled demand pulse when scoring both schedules.",
        "rows": rows,
    }


def run():
    snapshot = apply_event(fixture(variant="coordinated-demand"), Event.CANCEL)
    optimized = evaluate(snapshot)["optimization"]
    background = tuple(round(power * 1000) for power in optimized["demand"]["background_kw"])
    rows = compare_policies(snapshot, optimized, include_details=True)
    fixed_wmin = energy_wmin(snapshot, optimized["baseline"])
    started = perf_counter()
    greedy = _greedy_blocks(snapshot, background)
    greedy_duration = (perf_counter() - started) * 1000
    greedy_wmin = energy_wmin(snapshot, greedy)
    rows.insert(-1, {
        "policy": "Guarded block search",
        "status": "Validated greedy local optimum",
        "plan_kwh": round(greedy_wmin / WATT_MINUTES_PER_KWH, 6),
        "savings_kwh": round((fixed_wmin - greedy_wmin) / WATT_MINUTES_PER_KWH, 6),
        "duration_ms": greedy_duration,
        "schedule": greedy,
    })
    for row in rows:
        row.update(_metrics(snapshot, row.pop("schedule"), background))
        if row["duration_ms"] is not None:
            row["duration_ms"] = round(row["duration_ms"], 3)
    return {
        "status": "executed",
        "executed_at": datetime.now(UTC).isoformat(),
        "platform": f"{platform.system()} {platform.machine()}",
        "scenario_count": 1,
        "scope": "Synthetic two-lab demand, four controllable groups and ten 15-minute slots.",
        "constraints": ["Academic preparation and class service", "Protected instrument warm-up",
                        "Minimum operating periods", "At most one startup per slot"],
        "peak_definition": "Highest combined 15-minute average kW including modeled startup and forecast background.",
        "violation_definition": "Count of failed independent validator check categories on the final returned schedule.",
        "rows": rows,
        "ablation": _ablation(snapshot, optimized, background),
        "sensitivity": _demand_sensitivity(snapshot),
        "energy_optimal": optimized["energy_optimal"],
        "peak_optimal": optimized["peak_optimal"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("evidence/optimization_mission06.json"))
    args = parser.parse_args()
    args.out.write_text(json.dumps(run(), indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(f"Wrote coordinated demand results to {args.out}")


if __name__ == "__main__":
    main()

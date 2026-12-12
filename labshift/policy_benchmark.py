"""Compare the optimizer and simpler policies under identical service checks."""

from __future__ import annotations

from itertools import groupby
from time import perf_counter

from .domain import Snapshot
from .engine import WATT_MINUTES_PER_KWH, baseline_schedule, energy_wmin, slot_starts, solve
from .validator import validate


def compare_policies(snapshot: Snapshot, optimized: dict | None = None, *, include_details=False) -> list[dict]:
    """Measure validated choices and expose heuristic ties or unsafe raw proposals."""
    baseline = baseline_schedule(snapshot)
    baseline_wmin = energy_wmin(snapshot, baseline)
    plan = optimized if optimized is not None else solve(snapshot)
    rows = []

    def row(label, proposed, status, fallback=False, duration_ms=None):
        check = validate(snapshot, proposed)
        accepted = check["passed"]
        reasons = check["reasons"]
        if not accepted and fallback:
            proposed = baseline
            accepted = validate(snapshot, baseline)["passed"]
            status = "Rejected proposal. Keep current plan." if accepted else "Hold"
        if not accepted:
            proposed = baseline
        actual_wmin = energy_wmin(snapshot, proposed)
        rows.append({
            "policy": label,
            "status": status,
            "baseline_kwh": round(baseline_wmin / WATT_MINUTES_PER_KWH, 6),
            "plan_kwh": round(actual_wmin / WATT_MINUTES_PER_KWH, 6),
            "savings_kwh": round(max(0, baseline_wmin - actual_wmin) / WATT_MINUTES_PER_KWH, 6),
            "passed": accepted,
            "raw_proposal_rejected": bool(reasons),
            "reason": reasons[0] if reasons else "",
        })
        if include_details:
            rows[-1].update(schedule=proposed if accepted else None, duration_ms=duration_ms)

    def guarded_slots(candidate_source, label):
        """Build contiguous rule windows and validate their joint operating times."""
        started = perf_counter()
        proposed = {group: list(modes) for group, modes in baseline.items()}
        starts = slot_starts(snapshot)
        for group in snapshot.groups:
            if not group.controllable or group.id not in snapshot.comparison_groups:
                continue
            eligible_indices = []
            for index, start in enumerate(starts):
                if start < snapshot.as_of or not candidate_source(group.room_id, start):
                    continue
                trial = {key: list(modes) for key, modes in proposed.items()}
                trial[group.id][index] = "standby"
                checks = validate(snapshot, trial)["checks"]
                if all(check["passed"] for check in checks if check["code"] != "TIMING"):
                    eligible_indices.append(index)
            for _, contiguous in groupby(enumerate(eligible_indices), key=lambda pair: pair[1] - pair[0]):
                trial = {key: list(modes) for key, modes in proposed.items()}
                for _, index in contiguous:
                    trial[group.id][index] = "standby"
                if validate(snapshot, trial)["passed"] and energy_wmin(snapshot, trial) < energy_wmin(snapshot, proposed):
                    proposed = trial
        row(label, proposed, "Validated by shared service checks", duration_ms=(perf_counter() - started) * 1000)

    def cancelled_window(room_id, start):
        return any(
            booking.room_id == room_id and booking.status == "cancelled" and booking.start <= start < booking.end
            for booking in snapshot.bookings
        )

    def vacant_signal(room_id, _start):
        current = max((reading for reading in snapshot.occupancy
                       if reading.room_id == room_id and reading.observed_at <= snapshot.as_of),
                      key=lambda item: item.observed_at, default=None)
        return bool(current and current.state == "vacant")

    row("Fixed current plan", baseline, "Current policy")
    guarded_slots(cancelled_window, "Guarded timetable rule")
    guarded_slots(vacant_signal, "Guarded occupancy rule")
    row("CP-SAT", plan["plan"], plan["status"], fallback=True, duration_ms=plan["duration_ms"])
    return rows

"""Estimate interval-average demand from equipment modes and forecast background."""

from datetime import datetime
from math import ceil

from .engine import ACTIVE, STANDBY, slot_starts

SCOPE = "Both simulated lab meters. Equipment, startup energy and available background forecast."


def forecast_background(snapshot, predictions) -> tuple[int, ...] | None:
    """Subtract each model's reference equipment once per room, before reconciliation."""
    if not snapshot.meter_valid:
        return None
    room_ids = {group.room_id for group in snapshot.groups}
    points = {
        room: {datetime.fromisoformat(p["time"]): p for p in predictions.get(room, {}).get("points", [])}
        for room in sorted(room_ids)
    }
    background = []
    for start in slot_starts(snapshot):
        if any(start not in by_time for by_time in points.values()):
            # Forecasts exclude elapsed intervals. Solve the equipment-only objective.
            return None
        interval_kwh = sum(max(0, by_time[start]["kwh"] - by_time[start]["reference_equipment_kwh"])
                           for by_time in points.values())
        background.append(round(interval_kwh * 60_000 / snapshot.step_minutes))
    return tuple(background)


def schedule_demand(snapshot, schedule, background_w=None):
    if schedule is None:
        return None
    step = snapshot.step_minutes
    totals = list(background_w) if background_w is not None else [0] * len(slot_starts(snapshot))
    for group in snapshot.groups:
        previous = group.initial_state
        for index, mode in enumerate(schedule[group.id]):
            totals[index] += group.active_w if mode == ACTIVE else group.standby_w
            if previous == STANDBY and mode == ACTIVE:
                totals[index] += ceil(group.startup_wmin / step)
            previous = mode
    return totals


def demand_result(snapshot, baseline, plan, background_w):
    def kw(values):
        return [round(value / 1000, 3) for value in values] if values is not None else None

    baseline_kw = kw(schedule_demand(snapshot, baseline, background_w))
    plan_kw = kw(schedule_demand(snapshot, plan, background_w))
    return {
        "baseline_peak_kw": max(baseline_kw),
        "plan_peak_kw": max(plan_kw) if plan_kw is not None else None,
        "baseline_kw": baseline_kw,
        "plan_kw": plan_kw,
        "background_kw": kw(background_w),
        "forecast_used": background_w is not None,
        "comparison_scope": SCOPE if background_w is not None else "Modeled equipment across both simulated labs.",
    }

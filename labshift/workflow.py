"""Evaluate a frozen snapshot and prepare an explainable advisory."""

from datetime import datetime, timedelta
from uuid import uuid4

from .demand import demand_result, forecast_background
from .domain import Snapshot
from .engine import solve
from .forecast import forecast
from .impact import modeled_impact
from .scenario import ROOM_ID, sources
from .validator import validate


def standby_changes(snapshot: Snapshot, plan: dict | None, baseline: dict):
    return [
        (group_id, index)
        for group_id in snapshot.comparison_groups
        for index, mode in enumerate((plan or {}).get(group_id, ()))
        if mode == "standby" and baseline[group_id][index] != "standby"
    ]


def first_standby(snapshot: Snapshot, plan: dict | None, baseline: dict) -> datetime | None:
    changed_slots = standby_changes(snapshot, plan, baseline)
    if not changed_slots:
        return None
    return snapshot.start + timedelta(minutes=min(index for _, index in changed_slots) * snapshot.step_minutes)


def expiry(snapshot: Snapshot, start: datetime | None, affected_groups: set[str]) -> datetime | None:
    if start is None:
        return None
    relevant = [
        observation.observed_at + timedelta(minutes=snapshot.max_occupancy_age_minutes)
        for observation in snapshot.occupancy
        if observation.room_id in {
            group.room_id for group in snapshot.groups if group.id in affected_groups
        }
    ]
    return min([start + timedelta(minutes=snapshot.step_minutes), *relevant])


def validate_approval(snapshot: Snapshot, payload: dict) -> str | None:
    recommendation = payload["recommendation"]
    if recommendation["status"] != "review":
        return "The current decision is not available for review."
    if recommendation.get("expires_at") and snapshot.as_of > datetime.fromisoformat(recommendation["expires_at"]):
        return "The recommendation expired before the current review."
    plan = payload["optimization"]["plan"]
    check = validate(snapshot, plan, epoch=payload["epoch"])
    if not check["passed"]:
        return "Current evidence failed independent validation."
    baseline = payload["optimization"]["baseline"]
    start = first_standby(snapshot, plan, baseline)
    if start is None or snapshot.as_of != start:
        return "Advance the replay to the standby start and confirm vacancy."
    affected_groups = {group_id for group_id, _ in standby_changes(snapshot, plan, baseline)}
    relevant_rooms = {group.room_id for group in snapshot.groups if group.id in affected_groups}
    confirmed = {
        observation.room_id for observation in snapshot.occupancy
        if observation.state == "vacant" and observation.observed_at >= start
    }
    if not relevant_rooms <= confirmed:
        return "An at-start vacancy confirmation is required."
    return None


def reconcile_forecast(snapshot: Snapshot, forecast_result: dict, baseline: dict, room_id: str = ROOM_ID):
    """Replace reference-fixture equipment load with the known current plan."""
    if not snapshot.meter_valid:
        return
    step = timedelta(minutes=snapshot.step_minutes)
    matched = 0
    for point in forecast_result["points"]:
        index, remainder = divmod(datetime.fromisoformat(point["time"]) - snapshot.start, step)
        if remainder or not 0 <= index < (snapshot.end - snapshot.start) // step:
            continue
        known_wmin = 0
        for group in snapshot.groups:
            if group.room_id != room_id:
                continue
            states = baseline[group.id]
            current = states[index]
            previous = states[index - 1] if index else group.initial_state
            watts = group.active_w if current == "active" else group.standby_w
            known_wmin += watts * snapshot.step_minutes
            if previous == "standby" and current == "active":
                known_wmin += group.startup_wmin
        reference = point["reference_equipment_kwh"]
        known = known_wmin / 60_000
        point["known_equipment_kwh"] = round(known, 6)
        for field in ("kwh", "baseline_kwh", "lower_kwh", "upper_kwh", "lightgbm_kwh"):
            if point.get(field) is not None:
                background = max(0, point[field] - reference)
                point[field] = round(known + background, 5)
        matched += 1
    forecast_result["comparison_reconciliation"] = {
        "slots": matched,
        "method": "Known current-plan equipment energy plus forecasted nonnegative background load.",
    }


def evaluate(snapshot: Snapshot) -> dict:
    predictions = {
        room_id: forecast(snapshot.as_of, room_id=room_id, weather_available=snapshot.weather_valid,
                          weather_vintages=snapshot.weather)
        for room_id in sorted({group.room_id for group in snapshot.groups})
    }
    coordinated = snapshot.variant == "coordinated-demand"
    background = forecast_background(snapshot, predictions) if coordinated else None
    optimization = solve(snapshot, background_w=background)
    plan = optimization.get("plan")
    validation = validate(snapshot, plan, epoch=snapshot.epoch) if plan is not None else {
        "passed": False, "checks": [], "reasons": ["No feasible, evidence-supported schedule to review."],
    }
    for room_id, room_forecast in predictions.items():
        reconcile_forecast(snapshot, room_forecast, optimization["baseline"], room_id)
    prediction = predictions.get(ROOM_ID) or next(iter(predictions.values()))
    for candidate in optimization["candidates"]:
        candidate_forecast = predictions[candidate["room_id"]]
        start_at = datetime.fromisoformat(candidate["start"])
        end_at = datetime.fromisoformat(candidate["end"])
        points = [
            point["kwh"] for point in candidate_forecast["points"]
            if start_at <= datetime.fromisoformat(point["time"]) < end_at
        ]
        if len(points) * snapshot.step_minutes == (end_at - start_at).total_seconds() / 60:
            candidate["forecast_room_kwh"] = round(sum(points), 5)
            candidate["forecast_origin"] = candidate_forecast["origin"]
            candidate["forecast_scope"] = "Forecasted room meter, not equipment-group savings."
            candidate["forecast_peak_kw"] = round(max(points) * 60 / snapshot.step_minutes, 3)
    optimization["candidates"].sort(key=lambda item: (-item.get("forecast_peak_kw", -1),
                                                       -item["potential_kwh"], item["start"]))
    for position, candidate in enumerate(optimization["candidates"], start=1):
        candidate["priority"] = position
    changes = standby_changes(snapshot, plan, optimization["baseline"])
    start = first_standby(snapshot, plan, optimization["baseline"])
    rooms_in_scope = {group.room_id for group in snapshot.groups if group.id in snapshot.comparison_groups}
    replacement = max(
        (booking for booking in snapshot.bookings if booking.room_id in rooms_in_scope
         and booking.status == "scheduled" and booking.end > max(snapshot.start, snapshot.as_of)
         and booking.start - timedelta(minutes=booking.prep_minutes) < snapshot.end
         and (booking.revision > 1 or booking.id.startswith("LAB-REQ-") or booking.known_at == snapshot.as_of)),
        key=lambda booking: booking.known_at or snapshot.as_of, default=None,
    )
    valid_candidate = bool(
        snapshot.meter_valid and validation["passed"] and optimization["savings_kwh"] > 0 and start
        and start >= snapshot.as_of
    )
    if valid_candidate:
        reason = (
            "Eligible workstations can use standby while preparation and essential services stay protected. "
            "Confirm vacancy at the standby start."
        )
    elif not snapshot.meter_valid:
        reason = "Meter-to-equipment mapping is unavailable. The energy opportunity cannot be verified."
    elif replacement:
        preparation = replacement.start - timedelta(minutes=replacement.prep_minutes)
        reason = (f"The revised booking requires class service at {replacement.start:%H:%M}. "
                  f"Preparation from {preparation:%H:%M} is protected.")
    elif any(observation.state == "occupied" and observation.room_id in rooms_in_scope
             for observation in snapshot.occupancy):
        reason = "Observed occupancy protects the affected room and equipment."
    elif not rooms_in_scope <= {observation.room_id for observation in snapshot.occupancy} or any(
        observation.room_id in rooms_in_scope and (
        observation.state == "unknown" or
        snapshot.as_of - observation.observed_at > timedelta(minutes=snapshot.max_occupancy_age_minutes))
        for observation in snapshot.occupancy
    ):
        reason = "Vacancy evidence is missing, stale, or uncertain. Preserve the operating schedule."
    elif snapshot.workloads:
        reason = "The protected workload requires the workstation group to stay active."
    elif not validation["passed"]:
        reason = validation["reasons"][0] if validation.get("reasons") else "The validator did not approve this schedule."
    else:
        reason = "Current bookings and service rules leave no eligible standby opportunity."
    if not valid_candidate and optimization["savings_kwh"] > 0:
        optimization.update(plan=None, optimized_kwh=optimization["baseline_kwh"],
                            savings_kwh=0.0, reduction_percent=0.0)
    impact = modeled_impact(optimization["savings_kwh"])
    optimization["modeled_inr"] = impact["modeled_inr"]
    optimization["impact"] = impact
    if coordinated:
        optimization["demand"] = demand_result(snapshot, optimization["baseline"], optimization["plan"], background)
    end = None
    if valid_candidate:
        indices = [index for _, index in changes]
        end = snapshot.start + timedelta(minutes=(max(indices) + 1) * snapshot.step_minutes) if indices else None
    expires_at = expiry(snapshot, start, {group_id for group_id, _ in changes}) if valid_candidate else None
    payload = {
        **snapshot.model_dump(mode="json"),
        "scenario": {"standard": "Teaching Lab A", "multi-room": "Teaching Labs A and B",
                     "coordinated-demand": "Coordinated demand"}[snapshot.variant],
        "sources": sources(snapshot),
        "forecast": prediction,
        "forecast_by_room": predictions,
        "optimization": optimization,
        "validation": validation,
        "recommendation": {
            "id": uuid4().hex,
            "status": "review" if valid_candidate else "hold",
            "reason": reason,
            "start": start.isoformat() if valid_candidate else None,
            "end": end.isoformat() if end else None,
            "expires_at": expires_at.isoformat() if expires_at else None,
            "can_approve": False,
        },
    }
    if valid_candidate:
        payload["recommendation"]["can_approve"] = validate_approval(snapshot, payload) is None
    return payload


def verification(payload: dict) -> dict:
    """Simulate reading back chosen equipment modes with the declared power ratings."""
    snapshot = Snapshot.model_validate({key: payload[key] for key in Snapshot.model_fields if key in payload})
    groups = {group.id: group for group in snapshot.groups}
    plan = payload["optimization"]["plan"]
    observed = 0
    slots = []
    for group_id in snapshot.comparison_groups:
        group = groups[group_id]
        before = group.initial_state
        for index, after in enumerate(plan[group_id]):
            watts = group.active_w if after == "active" else group.standby_w
            wmin = watts * snapshot.step_minutes
            if before == "standby" and after == "active":
                wmin += group.startup_wmin
            observed += wmin
            slots.append({"group_id": group_id,
                          "start": (snapshot.start + timedelta(minutes=index * snapshot.step_minutes)).isoformat(),
                          "wh": wmin / 60})
            before = after
    baseline = payload["optimization"]["baseline_kwh"]
    return {"label": "Simulated meter readback", "origin": "simulated",
            "baseline_kwh": baseline, "observed_kwh": round(observed / 60_000, 6),
            "difference_kwh": round(baseline - observed / 60_000, 6), "readings": slots}

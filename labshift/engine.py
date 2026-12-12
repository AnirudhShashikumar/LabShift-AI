"""Compute advisory equipment schedules in integer watt-minutes with CP-SAT."""

from __future__ import annotations

from datetime import timedelta
from math import ceil
from time import perf_counter

from ortools.sat.python import cp_model

from .domain import Snapshot


ACTIVE = "active"
STANDBY = "standby"
WATT_MINUTES_PER_KWH = 60_000


def slot_starts(snapshot: Snapshot):
    step = timedelta(minutes=snapshot.step_minutes)
    count, remainder = divmod(snapshot.end - snapshot.start, step)
    if count < 1 or remainder:
        raise ValueError("The schedule horizon must contain complete equipment slots.")
    return [snapshot.start + index * step for index in range(count)]


def baseline_schedule(snapshot: Snapshot):
    """Retain existing mode obligations, then follow the active current plan."""
    starts = slot_starts(snapshot)
    count = len(starts)
    schedule = {}
    for group in snapshot.groups:
        if not group.controllable:
            schedule[group.id] = [group.initial_state] * count
            continue
        carryover = 0
        if group.initial_state == STANDBY:
            carryover = min(count, max(0, group.min_standby - group.initial_slots))
            if count - carryover < group.min_active:
                carryover = count
        if group.current_policy_state == STANDBY:
            target = next((index for index, start in enumerate(starts) if any(
                booking.room_id == group.room_id and booking.status == "scheduled"
                and start < booking.end
                and booking.start - timedelta(minutes=booking.prep_minutes)
                    < start + timedelta(minutes=snapshot.step_minutes)
                for booking in snapshot.bookings
            ) or any(
                work.group_id == group.id and start < work.end
                and work.start < start + timedelta(minutes=snapshot.step_minutes)
                for work in snapshot.workloads
            )), count)
            carryover = max(carryover, target)
        schedule[group.id] = [STANDBY] * carryover + [ACTIVE] * (count - carryover)
    return schedule


def energy_wmin(snapshot: Snapshot, schedule: dict, *, group_ids=None) -> int:
    """Sum affected group/slot energy exactly once, including restart costs."""
    scope = set(snapshot.comparison_groups if group_ids is None else group_ids)
    total = 0
    for group in snapshot.groups:
        if group.id not in scope or not group.controllable:
            continue
        previous = group.initial_state
        for state in schedule[group.id]:
            total += snapshot.step_minutes * (group.active_w if state == ACTIVE else group.standby_w)
            if state == ACTIVE and previous == STANDBY:
                total += group.startup_wmin
            previous = state
    return total


def _bookings_at_latest_revision(bookings):
    latest = {}
    for booking in bookings:
        latest[booking.id] = max(latest.get(booking.id, booking.revision), booking.revision)
    return [booking for booking in bookings if booking.revision == latest[booking.id]]


def _vacancy_reasons(snapshot: Snapshot, room_id: str) -> list[str]:
    observations = [
        item for item in snapshot.occupancy if item.room_id == room_id and item.observed_at <= snapshot.as_of
    ]
    if not observations:
        return ["Occupancy unavailable"]
    latest = max(item.observed_at for item in observations)
    states = {item.state for item in observations if item.observed_at == latest}
    if snapshot.as_of - latest > timedelta(minutes=snapshot.max_occupancy_age_minutes):
        return ["Occupancy observation is stale"]
    if states != {"vacant"}:
        return ["Occupied" if states == {"occupied"} else "Occupancy unknown or contradictory"]
    return []


def _slot_policy(snapshot, group, starts, baseline, bookings):
    if not group.controllable or group.id not in snapshot.comparison_groups:
        return [(mode, ["Protected equipment or outside comparison scope"]) for mode in baseline]

    step = timedelta(minutes=snapshot.step_minutes)
    room_bookings = [
        (booking.start - timedelta(minutes=booking.prep_minutes), booking.end)
        for booking in bookings
        if booking.room_id == group.room_id and booking.status == "scheduled"
    ]
    workloads = [work for work in snapshot.workloads if work.group_id == group.id]
    room_reasons = _vacancy_reasons(snapshot, group.room_id)
    if not snapshot.meter_valid:
        room_reasons.append("Meter mapping is unverified")

    policy = []
    for index, start in enumerate(starts):
        if start < snapshot.as_of:
            policy.append((baseline[index], ["Elapsed interval stays on its original plan"]))
            continue
        end = start + step
        reasons = list(room_reasons)
        if any(start < booked_end and booked_start < end for booked_start, booked_end in room_bookings):
            reasons.append("Academic booking or preparation")
        reasons.extend(
            f"Protected workload: {work.label}" for work in workloads if start < work.end and work.start < end
        )
        policy.append((ACTIVE if reasons else None, reasons))
    return policy


def _candidates(snapshot, group, starts, slot_policy, baseline, bookings):
    step = timedelta(minutes=snapshot.step_minutes)
    open_slots = [
        required is None and baseline[index] == ACTIVE for index, (required, _) in enumerate(slot_policy)
    ]
    cancelled = any(booking.room_id == group.room_id and booking.status == "cancelled" for booking in bookings)
    candidates = []
    first = 0
    while first < len(starts):
        if not open_slots[first]:
            first += 1
            continue
        last = first + 1
        while last < len(starts) and open_slots[last]:
            last += 1
        start, end = starts[first], starts[last - 1] + step
        gross_wmin = (last - first) * snapshot.step_minutes * (group.active_w - group.standby_w)
        if gross_wmin > 0:
            candidates.append({
                "group_id": group.id,
                "group_label": group.label,
                "room_id": group.room_id,
                "start": start.isoformat(),
                "end": end.isoformat(),
                "trigger": "Booking cancellation" if cancelled else "Fresh vacant room under active policy",
                "potential_kwh": round(gross_wmin / WATT_MINUTES_PER_KWH, 6),
                "evidence": ["Fresh aggregate vacancy", "Valid meter mapping", "Allowed standby mode"],
                "conditions": ["Confirm vacancy at standby start", "Validate minimum operating periods"],
            })
        first = last
    return candidates


def _group_variables(model, group, rule, step_minutes):
    count = len(rule)
    modes = [model.new_bool_var(f"{group.id}:{index}:active") for index in range(count)]
    previous = int(group.initial_state == ACTIVE)
    min_initial = group.min_active if previous else group.min_standby
    carryover = max(0, min_initial - group.initial_slots)
    primary, changes, starts = [], [], []
    for index, current in enumerate(modes):
        required, _ = rule[index]
        if index < carryover:
            model.add(current == int(group.initial_state == ACTIVE))
        if required is not None:
            model.add(current == int(required == ACTIVE))

        turn_on = model.new_bool_var(f"{group.id}:{index}:on")
        turn_off = model.new_bool_var(f"{group.id}:{index}:off")
        model.add(current - previous == turn_on - turn_off)
        model.add_at_most_one(turn_on, turn_off)
        for direction, minimum, state in (
            (turn_on, group.min_active, 1),
            (turn_off, group.min_standby, 0),
        ):
            end = index + minimum
            if end > count:
                model.add(direction == 0)
            else:
                model.add(sum(modes[index:end]) == minimum * state).only_enforce_if(direction)
        primary.extend((current * step_minutes * (group.active_w - group.standby_w),
                        turn_on * group.startup_wmin))
        changes.extend((turn_on, turn_off))
        starts.append(turn_on)
        previous = current
    return modes, primary, changes, starts


def _make_solver(seconds):
    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = 26
    return solver


def _peak_variable(model, snapshot, all_modes, group_startups, background_w):
    step = snapshot.step_minutes
    maximum_equipment_w = sum(group.active_w + ceil(group.startup_wmin / step) for group in snapshot.groups)
    peak = model.new_int_var(0, maximum_equipment_w + max(background_w), "max_interval_w")
    for index, background in enumerate(background_w):
        powers = [
            group.standby_w + all_modes[group.id][index] * (group.active_w - group.standby_w)
            + group_startups[group.id][index] * ceil(group.startup_wmin / step)
            for group in snapshot.groups
        ]
        model.add(peak >= background + sum(powers))
    return peak


def solve(snapshot: Snapshot, *, timeout_seconds: float = 5.0, background_w: tuple[int, ...] | None = None) -> dict:
    """Minimize modeled energy. Coordinate demand among equal-energy plans when requested."""
    started = perf_counter()
    starts = slot_starts(snapshot)
    baseline = baseline_schedule(snapshot)
    baseline_wmin = energy_wmin(snapshot, baseline)
    latest_bookings = _bookings_at_latest_revision(snapshot.bookings)
    model = cp_model.CpModel()
    all_modes, primary, changes = {}, [], []
    candidates, constraints, startups = [], set(), {}
    for group in snapshot.groups:
        policy = _slot_policy(snapshot, group, starts, baseline[group.id], latest_bookings)
        candidates.extend(_candidates(snapshot, group, starts, policy, baseline[group.id], latest_bookings))
        constraints.update(reason for _, reasons in policy for reason in reasons)
        modes, energy, transitions, group_starts = _group_variables(model, group, policy, snapshot.step_minutes)
        all_modes[group.id] = modes
        primary.extend(energy)
        changes.extend(transitions)
        startups[group.id] = group_starts
    if snapshot.max_startups_per_slot is not None:
        for simultaneous in zip(*startups.values(), strict=True):
            model.add(sum(simultaneous) <= snapshot.max_startups_per_slot)
        constraints.add(f"Shared circuit: at most {snapshot.max_startups_per_slot} equipment startup per slot")
    constraints.add("Honor minimum operating periods and the horizon boundary")
    energy = sum(primary)
    peak = None
    if snapshot.variant == "coordinated-demand":
        if background_w is not None and len(background_w) != len(starts):
            raise ValueError("Demand estimates must cover every comparison interval.")
        peak = _peak_variable(model, snapshot, all_modes, startups, background_w or (0,) * len(starts))
        constraints.add("Among minimum-energy schedules, minimize the highest 15-minute demand")
    model.minimize(energy if peak is not None else (len(changes) + 1) * energy + sum(changes))
    solver = _make_solver(timeout_seconds)
    result = solver.solve(model)
    status = solver.status_name(result)
    energy_optimal = result == cp_model.OPTIMAL
    peak_optimal = None
    if peak is not None and energy_optimal:
        peak_optimal = False
        status = "FEASIBLE"
        remaining = timeout_seconds - (perf_counter() - started)
        if remaining > 0:
            model.add(energy == solver.value(energy))
            model.minimize((len(changes) + 1) * peak + sum(changes))
            secondary = _make_solver(remaining)
            secondary_status = secondary.solve(model)
            if secondary_status in (cp_model.FEASIBLE, cp_model.OPTIMAL):
                solver, result = secondary, secondary_status
                status = solver.status_name(result)
                peak_optimal = result == cp_model.OPTIMAL
    plan, optimized_wmin = None, baseline_wmin
    if result in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        plan = {
            group_id: [ACTIVE if solver.value(mode) else STANDBY for mode in modes]
            for group_id, modes in all_modes.items()
        }
        optimized_wmin = energy_wmin(snapshot, plan)
        if optimized_wmin > baseline_wmin:
            # A safe plan can require additional service energy. It is no standby advisory.
            constraints.add("The protected service plan exceeds the current comparison energy")
    if status not in {"OPTIMAL", "FEASIBLE", "INFEASIBLE", "UNKNOWN"}:
        constraints.add(f"CP-SAT returned {status}")
        status = "HOLD"
    if not snapshot.meter_valid and plan is not None:
        plan, optimized_wmin, status = None, baseline_wmin, "HOLD"

    savings_wmin = max(0, baseline_wmin - optimized_wmin)
    return {
        "status": status,
        "baseline": baseline,
        "plan": plan,
        "baseline_kwh": round(baseline_wmin / WATT_MINUTES_PER_KWH, 6),
        "optimized_kwh": round(optimized_wmin / WATT_MINUTES_PER_KWH, 6),
        "savings_kwh": round(savings_wmin / WATT_MINUTES_PER_KWH, 6),
        "reduction_percent": round(100 * savings_wmin / baseline_wmin, 1) if baseline_wmin else 0.0,
        "duration_ms": round((perf_counter() - started) * 1_000, 3),
        "candidates": candidates,
        "constraints": sorted(constraints),
        "energy_optimal": energy_optimal,
        "peak_optimal": peak_optimal,
    }

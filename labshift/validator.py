"""Independently validate a submitted plan against the underlying service evidence."""

from __future__ import annotations

from datetime import timedelta

from .domain import Snapshot


def validate(snapshot: Snapshot, plan: dict | None, *, epoch: int | None = None) -> dict:
    """Reconstruct operating rules without trusting any scheduler output or constraints."""
    checks = []

    def record(code, success, violations):
        checks.append({
            "code": code,
            "detail": " ".join(violations) if violations else success,
            "passed": not violations,
        })

    def result():
        reasons = [check["detail"] for check in checks if not check["passed"]]
        return {"passed": not reasons, "checks": checks, "reasons": reasons}

    step = timedelta(minutes=snapshot.step_minutes)
    count, remainder = divmod(snapshot.end - snapshot.start, step)
    record(
        "HORIZON",
        "Schedule covers complete intervals and remains within the current decision horizon.",
        ["Schedule interval is closed or malformed."]
        if remainder or count < 1 or snapshot.as_of >= snapshot.end else [],
    )
    record(
        "VERSION",
        f"Policy and booking snapshot epoch {snapshot.epoch} checked.",
        [f"Plan epoch {epoch} is outdated. Current epoch is {snapshot.epoch}."]
        if epoch is not None and epoch != snapshot.epoch else [],
    )
    groups = {group.id: group for group in snapshot.groups}
    missing = set(groups).difference(plan or {})
    extra = set(plan or {}).difference(groups)
    malformed = []
    if plan is None or missing or extra:
        malformed.append(f"Schedule must cover exactly its equipment scope. Missing: {sorted(missing)}. "
                         f"Unexpected: {sorted(extra)}.")
    if plan:
        for group_id, modes in plan.items():
            if (
                not isinstance(modes, (list, tuple)) or len(modes) != count
                or any(mode not in ("active", "standby") for mode in modes)
            ):
                malformed.append(f"{group_id} needs exactly {count} legal equipment states.")
    record("SCHEDULE_SHAPE", "Equipment scope, interval count and operating states checked.", malformed)
    if malformed or remainder or count < 1:
        return result()

    latest_by_id = {}
    for booking in snapshot.bookings:
        latest_by_id[booking.id] = max(latest_by_id.get(booking.id, booking.revision), booking.revision)
    protected_bookings = [
        item for item in snapshot.bookings
        if item.revision == latest_by_id[item.id] and item.status == "scheduled"
    ]
    freshness = timedelta(minutes=snapshot.max_occupancy_age_minutes)
    violations = {code: [] for code in ("SCOPE", "BOOKING_SERVICE", "OCCUPANCY", "WORKLOAD", "TIMING", "METER")}
    startups = [0] * count

    for group_id, modes in plan.items():
        group = groups[group_id]
        scoped = group.controllable and group_id in snapshot.comparison_groups
        room_observations = [
            item for item in snapshot.occupancy if item.room_id == group.room_id and item.observed_at <= snapshot.as_of
        ]
        observed_at = max((item.observed_at for item in room_observations), default=None)
        vacancy_confirmed = (
            observed_at is not None
            and snapshot.as_of - observed_at <= freshness
            and {item.state for item in room_observations if item.observed_at == observed_at} == {"vacant"}
        )
        previous_mode, mode_slots = group.initial_state, group.initial_slots
        remaining_standby = max(0, group.min_standby - group.initial_slots)
        if group.initial_state == "standby" and remaining_standby + group.min_active > count:
            remaining_standby = count
        if group.initial_state != "standby":
            remaining_standby = 0
        if group.current_policy_state == "standby":
            limit = count
            for slot in range(count):
                begins = snapshot.start + slot * step
                finishes = begins + step
                booking_due = any(
                    booking.room_id == group.room_id
                    and booking.start - timedelta(minutes=booking.prep_minutes) < finishes
                    and begins < booking.end for booking in protected_bookings
                )
                work_due = any(
                    work.group_id == group.id and work.start < finishes and begins < work.end
                    for work in snapshot.workloads
                )
                if booking_due or work_due:
                    limit = slot
                    break
            remaining_standby = max(remaining_standby, limit)

        for index, mode in enumerate(modes):
            start = snapshot.start + index * step
            end = start + step
            subject = f"{group_id} {start.isoformat()}"
            reference = (
                group.initial_state if not group.controllable
                else "standby" if index < remaining_standby
                else "active"
            )
            if (not scoped or start < snapshot.as_of) and mode != reference:
                violations["SCOPE"].append(f"{subject}: protected, unscoped or elapsed slot changed.")
            if mode == "standby" and scoped and start >= snapshot.as_of:
                if not snapshot.meter_valid:
                    violations["METER"].append(f"{subject}: standby has no valid meter-to-equipment mapping.")
                if not vacancy_confirmed:
                    violations["OCCUPANCY"].append(f"{subject}: fresh unambiguous vacancy unavailable.")
                for booking in protected_bookings:
                    preparation = booking.start - timedelta(minutes=booking.prep_minutes)
                    if booking.room_id == group.room_id and start < booking.end and preparation < end:
                        violations["BOOKING_SERVICE"].append(
                            f"{subject}: standby overlaps booking or preparation for {booking.id}."
                        )
                for work in snapshot.workloads:
                    if work.group_id == group_id and start < work.end and work.start < end:
                        violations["WORKLOAD"].append(f"{subject}: standby interrupts {work.label}.")

            if mode == previous_mode:
                mode_slots += 1
            else:
                if mode == "active":
                    startups[index] += 1
                prior_minimum = group.min_active if previous_mode == "active" else group.min_standby
                new_minimum = group.min_active if mode == "active" else group.min_standby
                if mode_slots < prior_minimum or count - index < new_minimum:
                    violations["TIMING"].append(
                        f"{subject}: transition violates a minimum operating period or horizon boundary."
                    )
                previous_mode, mode_slots = mode, 1

    successes = {
        "SCOPE": "Protected, unscoped and elapsed equipment keeps its current plan.",
        "BOOKING_SERVICE": "No planned standby overlaps a protected booking or preparation window.",
        "OCCUPANCY": "Standby plan uses fresh aggregate vacancy evidence. Reconfirm at standby start.",
        "WORKLOAD": "Protected workloads keep their required equipment mode.",
        "TIMING": "Minimum active and standby periods and horizon boundary checked.",
        "METER": "Standby comparison traces to mapped equipment.",
    }
    for code, success in successes.items():
        samples = violations[code][:4]
        if len(violations[code]) > 4:
            samples.append(f"{len(violations[code]) - 4} additional affected slots.")
        record(code, success, samples)
    if snapshot.max_startups_per_slot is not None:
        record("SHARED_CIRCUIT", "Simultaneous equipment startups stay within the shared circuit limit.", [
            f"Slot {index + 1}: {total} startups exceed the configured limit."
            for index, total in enumerate(startups) if total > snapshot.max_startups_per_slot
        ])
    return result()

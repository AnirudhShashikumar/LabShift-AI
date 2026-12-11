"""Campus commands and projections over the authoritative energy snapshot."""

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Literal
from uuid import uuid4

from pydantic import AwareDatetime, Field

from .domain import Booking, Input, MeterReading, Observation, Snapshot, Workload
from .monitoring import apply_sample
from .operations import OperationsError, apply_operation, initial_operations

ROOMS = {
    "lab-a": {"id": "lab-a", "label": "Teaching Lab A", "building": "Academic East", "capacity": 36},
    "lab-b": {"id": "lab-b", "label": "Teaching Lab B", "building": "Academic East", "capacity": 24},
}
PROTECTION_LABEL = "Operator equipment restriction"


class BookingFields(Input):
    id: str | None = Field(default=None, min_length=1, max_length=90)
    room_id: str | None = None
    start: AwareDatetime | None = None
    end: AwareDatetime | None = None
    prep_minutes: int | None = Field(default=None, ge=0, le=120)


class OccupancyFields(Input):
    room_id: str
    count: int = Field(ge=0, le=200)
    confidence: float = Field(default=1.0, ge=0, le=1)
    mode: Literal["simulation", "trace", "replay"] = "simulation"
    observed_at: AwareDatetime | None = None


class StateFields(Input):
    group_id: str
    state: Literal["active", "standby"]


class ProtectionFields(Input):
    group_id: str
    enabled: bool


class MeterFields(Input):
    group_id: str
    start: AwareDatetime
    end: AwareDatetime
    wh: float = Field(ge=0, le=100_000)
    origin: Literal["simulated", "operator reported"] = "simulated"


@dataclass(frozen=True)
class Change:
    title: str
    detail: str
    entity: str
    source: str
    snapshot: Snapshot | None = None
    verification: bool = False


def initial_campus():
    return {**initial_operations(), "rooms": list(ROOMS.values()), "monitoring": {}}


def project_campus(snapshot, campus):
    observations = {observation.room_id: observation for observation in snapshot.occupancy}
    modeled_rooms = {group.room_id for group in snapshot.groups}
    rooms = [room for room in campus["rooms"] if room["id"] in modeled_rooms]
    monitoring = {}
    for room in rooms:
        room_id = room["id"]
        record = campus["monitoring"].get(room_id, {})
        observation = observations.get(room_id)
        stored_time = datetime.fromisoformat(record["observed_at"]) if record.get("observed_at") else None
        if observation and observation.observed_at != stored_time:
            record = {
                "state": observation.state,
                "observed_at": observation.observed_at.isoformat(),
                "count": 1 if observation.state == "occupied" else 0 if observation.state == "vacant" else None,
                "mode": observation.origin,
                "reason": "Scenario-derived aggregate evidence",
            }
        age = (snapshot.as_of - observation.observed_at).total_seconds() if observation else None
        stale = age is None or age > snapshot.max_occupancy_age_minutes * 60
        monitoring[room_id] = {**record, "state": "unknown" if stale else record.get("state", "unknown"),
                               "age_seconds": age, "stale": stale}
    return {**campus, "rooms": rooms, "monitoring": monitoring}


def revised(snapshot, **fields):
    return Snapshot.model_validate({**snapshot.model_dump(), "epoch": snapshot.epoch + 1, **fields})


def schedule(snapshot, action, data):
    fields = BookingFields.model_validate(data)
    existing = next((booking for booking in snapshot.bookings if booking.id == fields.id), None)
    creating = action == "booking_create"
    cancelling = action == "booking_cancel"
    if creating and existing:
        raise OperationsError("That booking identifier already exists.")
    if not creating and (existing is None or existing.end <= snapshot.as_of):
        raise OperationsError("Select a current booking to update.")
    if cancelling:
        if existing.status == "cancelled":
            raise OperationsError("This booking is already cancelled.")
        booking = existing.model_copy(update={"status": "cancelled", "revision": existing.revision + 1,
                                              "known_at": snapshot.as_of})
    else:
        room_id = fields.room_id or (existing.room_id if existing else None)
        start = fields.start or (existing.start if existing else None)
        end = fields.end or (existing.end if existing else None)
        if room_id not in {group.room_id for group in snapshot.groups} or start is None or end is None:
            raise OperationsError("A modeled room, start and end are required.")
        if not snapshot.as_of <= start < end <= snapshot.as_of + timedelta(days=14) or end.date() != start.date():
            raise OperationsError("Choose a future positive booking interval within 14 demo days.")
        if any(item != existing and item.room_id == room_id and item.status == "scheduled"
               and start < item.end and item.start < end for item in snapshot.bookings):
            raise OperationsError("This room already has a conflicting scheduled booking.")
        prep = fields.prep_minutes if fields.prep_minutes is not None else existing.prep_minutes if existing else 30
        booking = Booking(id=fields.id or uuid4().hex, room_id=room_id, start=start, end=end,
                          status="scheduled", prep_minutes=prep,
                          revision=existing.revision + 1 if existing else 1, known_at=snapshot.as_of)
    return revised(snapshot, bookings=(*[item for item in snapshot.bookings if item.id != booking.id], booking)), booking


def occupancy_sample(snapshot, campus, data):
    fields = OccupancyFields.model_validate(data)
    if fields.room_id not in ROOMS or fields.count > ROOMS[fields.room_id]["capacity"]:
        raise OperationsError("Choose a modeled room and an aggregate count within its capacity.")
    at = fields.observed_at or snapshot.as_of + timedelta(seconds=2)
    if not snapshot.as_of <= at < snapshot.end:
        raise OperationsError("Occupancy timestamps must be current and inside the active replay.")
    mode = "replay" if fields.mode == "trace" else fields.mode
    prior = campus["monitoring"].get(fields.room_id)
    observed = next((row for row in snapshot.occupancy if row.room_id == fields.room_id), None)
    if prior and observed and datetime.fromisoformat(prior["observed_at"]) != observed.observed_at:
        prior = None
    sensor = apply_sample(prior, count=fields.count,
                          at=at.isoformat(), confidence=fields.confidence, mode=mode)
    if not sensor["accepted"]:
        raise OperationsError(sensor["reason"])
    campus["monitoring"][fields.room_id] = sensor
    # Freshness is established by the observation stream. A vacancy never
    # overrides academic, version, workload or meter guards.
    observation = Observation(room_id=fields.room_id, state=sensor["state"],
                              observed_at=sensor["observed_at"], origin=mode)
    update = revised(snapshot, as_of=at,
                     occupancy=(*[row for row in snapshot.occupancy if row.room_id != fields.room_id], observation))
    return Change("Aggregate occupancy received", sensor["reason"], fields.room_id, mode, update)


def equipment(snapshot, action, data):
    state_change = action == "equipment_state"
    fields = (StateFields if state_change else ProtectionFields).model_validate(data)
    group = next((group for group in snapshot.groups if group.id == fields.group_id), None)
    if group is None:
        raise OperationsError("Select an equipment group mapped to the campus.")
    if state_change:
        if not group.controllable and fields.state != group.initial_state:
            raise OperationsError("Protected essential equipment cannot be changed in the replay.")
        changed = group.model_copy(update={"initial_state": fields.state, "current_policy_state": fields.state})
        update = revised(snapshot, groups=tuple(changed if item.id == group.id else item for item in snapshot.groups))
        return Change("Equipment state reported", f"{group.label} reported {fields.state}. Baseline recalculated.",
                      group.id, "simulation", update)
    workloads = tuple(item for item in snapshot.workloads
                      if item.group_id != group.id or item.label != PROTECTION_LABEL)
    if fields.enabled:
        workloads = (*workloads, Workload(group_id=group.id, start=snapshot.start,
                                           end=snapshot.end, label=PROTECTION_LABEL))
    update = revised(snapshot, workloads=workloads)
    return Change("Equipment restriction changed", f"{group.label} restriction {'enabled' if fields.enabled else 'released'}.",
                  group.id, "simulation", update)


def meter(snapshot, data, approved):
    fields = MeterFields.model_validate(data)
    step = timedelta(minutes=snapshot.step_minutes)
    if fields.end - fields.start != step or fields.start.minute % 15 or fields.start.second or fields.start.microsecond:
        raise OperationsError("Record a complete, quarter-hour meter interval on the slot grid.")
    if fields.end > snapshot.end or fields.end.date() != snapshot.start.date():
        raise OperationsError("Meter readings must fall within the replay day and end before its cutoff.")
    known = max(fields.end, snapshot.as_of)
    reading = MeterReading(**fields.model_dump(), known_at=known)
    complete = (*snapshot.meter_readings, reading)
    update = revised(snapshot, as_of=known, meter_readings=complete,
                     meter_valid=set(snapshot.comparison_groups) <= {item.group_id for item in complete})
    return Change("Meter interval recorded", f"{fields.wh:g} Wh. {fields.origin.capitalize()}; mapped by equipment group.",
                  fields.group_id, fields.origin, update, verification=approved)


def command(snapshot, campus, action, data, *, approved=False):
    if action in {"booking_create", "booking_revise", "booking_cancel"}:
        if any(request["id"] == data.get("id") for request in campus["labs"]["requests"]):
            raise OperationsError("Review or release this allocation through Lab requests.")
        update, booking = schedule(snapshot, action, data)
        title = {"booking_create": "Booking created", "booking_revise": "Booking revised",
                 "booking_cancel": "Booking cancelled"}[action]
        return Change(title, f"{booking.room_id} · booking revision {booking.revision}.", booking.id, "simulation", update)
    if action == "occupancy_sample":
        return occupancy_sample(snapshot, campus, data)
    if action in {"equipment_state", "equipment_protect"}:
        return equipment(snapshot, action, data)
    if action == "meter_reading":
        return meter(snapshot, data, approved)
    result = apply_operation(campus, action, data, snapshot)
    booking = result.get("booking")
    update = None
    if booking:
        exists = any(item.id == booking["id"] for item in snapshot.bookings)
        kind = "booking_cancel" if booking["status"] == "cancelled" else "booking_revise" if exists else "booking_create"
        update, _ = schedule(snapshot, kind, {key: value for key, value in booking.items() if key != "status"})
    return Change(result["title"], result["detail"], result["entity"], "simulation", update)


def clip_observation(snapshot, campus, room_id, inference):
    if room_id not in ROOMS:
        raise OperationsError("Select a modeled room.")
    record = inference["samples"][-1]
    at = datetime.fromisoformat(record["observed_at"])
    if not snapshot.as_of <= at < snapshot.end:
        raise OperationsError("The clip sample falls outside the active replay.")
    observation = Observation(room_id=room_id, state=record["state"], observed_at=at, origin="clip_inference")
    campus["monitoring"][room_id] = {
        **record, "detector": inference["detector"], "elapsed_ms": inference["elapsed_ms"],
        "sample_count": len(inference["samples"]),
    }
    update = revised(snapshot, as_of=at,
                     occupancy=(*[row for row in snapshot.occupancy if row.room_id != room_id], observation))
    detail = f"{len(inference['samples'])} frames analyzed. {record['reason']}"
    return Change("Local clip inference recorded", detail, room_id, "clip_inference", update)


def meter_verification(snapshot, baseline_kwh):
    """Count independently reported intervals against the approved comparison coverage."""
    readings = [item for item in snapshot.meter_readings if item.group_id in snapshot.comparison_groups
                and snapshot.start <= item.start < item.end <= snapshot.end]
    step = timedelta(minutes=snapshot.step_minutes)
    expected = (snapshot.end - snapshot.start) // step * len(snapshot.comparison_groups)
    observed = sum(reading.wh for reading in readings) / 1000
    sources = sorted({item.origin for item in readings})
    completed = len(readings) == expected
    return {
        "label": "Meter evidence for approved comparison",
        "origin": ", ".join(sources) or "unavailable",
        "baseline_kwh": baseline_kwh,
        "observed_kwh": round(observed, 6),
        "difference_kwh": round(baseline_kwh - observed, 6) if completed else None,
        "coverage": {"received": len(readings), "expected": expected},
        "status": "complete" if completed else "partial",
        "observed_at": snapshot.as_of.isoformat(),
        "readings": [item.model_dump(mode="json") for item in readings],
    }

"""MARTIAN campus workflows adapted to the local LabShift operations ledger.

Allocation uses the overlap, capacity, review and FIFO rules from CampusFlow
prototype/resources.py. Mobility retains the eligible-bay, arrival and
overflow review rules from prototype/scenario.py.
"""

from __future__ import annotations

from datetime import datetime, timedelta
import re

from .domain import Snapshot
from .martian_mobility import MobilityError, initial_mobility, move_vehicle
from .scenario import when


class OperationsError(ValueError):
    """An operation conflicts with current availability or eligibility."""


HOLD = timedelta(minutes=10)
LABS = (
    {"id": "lab-a", "label": "Teaching Lab A", "capacity": 36, "features": ["Computers", "Projector"]},
    {"id": "lab-b", "label": "Teaching Lab B", "capacity": 24, "features": ["Computers", "Projector"]},
    {"id": "lab-c", "label": "Electronics Lab", "capacity": 40, "features": ["Projector", "Electronics"]},
)
SPORTS = {"racket": ("RKT", "Badminton racket", 5), "ball": ("BAL", "Football", 3),
          "kit": ("KIT", "Multi-sport kit", 4)}
ACTIVE_SEATS = {"held", "checked_in"}
ACTIVE_LABS = {"booked", "cancel_pending"}
ACTIVE_STOCK = {"reserved", "checked_out"}
DEMO_REQUESTERS = re.compile(r"DEMO-(0[1-9]|1[0-9]|2[0-4])")


def require(condition, reason):
    if not condition:
        raise OperationsError(reason)


def _value(data, key, choices):
    value = data.get(key)
    require(isinstance(value, str) and value in choices, f"Choose a valid {key}.")
    return value


def _number(data, key, minimum, maximum):
    value = data.get(key)
    require(type(value) is int and minimum <= value <= maximum,
            f"{key.capitalize()} must be a whole number from {minimum} to {maximum}.")
    return value


def _boolean(data, key):
    value = data.get(key, False)
    require(isinstance(value, bool), f"{key.capitalize()} must be true or false.")
    return value


def _select(records, entity_id, record_type):
    selected = next((record for record in records if record["id"] == entity_id), None)
    require(selected is not None, f"Choose a current {record_type}.")
    return selected


def _reply(title, detail, entity, booking=None):
    result = {"title": title, "detail": detail, "entity": entity}
    if booking is not None:
        result["booking"] = booking
    return result


def _clock(value):
    return datetime.fromisoformat(value)


def _overlaps(first, second):
    return first["start"] < second["end"] and second["start"] < first["end"]


def initial_operations() -> dict:
    clock = when(13, 15)
    seats = [
        {"id": f"{prefix}{number:02d}", "zone": zone, "protected": number in protected,
         "blocked_until": when(17).isoformat() if number <= reserved else None,
         "status": "reserved" if number <= reserved else "available"}
        for prefix, zone, capacity, protected, reserved in (
            ("Q", "Quiet", 12, {11, 12}, 9), ("G", "Group", 8, {8}, 2)
        )
        for number in range(1, capacity + 1)
    ]
    items = [
        {"id": f"{prefix}-{number:02d}", "type": kind, "label": label,
         "condition": "ready", "status": "available"}
        for kind, (prefix, label, count) in SPORTS.items() for number in range(1, count + 1)
    ]
    return {
        "clock": clock.isoformat(),
        "labs": {"catalog": [{**lab, "features": list(lab["features"])} for lab in LABS], "requests": []},
        "library": {"seats": seats, "requests": []},
        "sports": {"items": items, "requests": []},
        "mobility": initial_mobility(clock),
    }


def _time_input(value, reference):
    require(isinstance(value, str) and len(value) <= 35, "Enter a valid booking date and time.")
    try:
        if re.fullmatch(r"\d{2}:\d{2}", value):
            hour, minute = map(int, value.split(":"))
            return reference.replace(hour=hour, minute=minute, second=0, microsecond=0)
        parsed = datetime.fromisoformat(value)
    except ValueError as error:
        raise OperationsError("Enter a valid booking date and time.") from error
    return parsed.replace(tzinfo=reference.tzinfo) if parsed.tzinfo is None else parsed.astimezone(reference.tzinfo)


def _lab_conflict(labs, snapshot, room_id, start, end, *, exclude=None):
    window = {"start": start, "end": end}
    if any(booking.status == "scheduled" and booking.room_id == room_id and booking.id != exclude
           and _overlaps(window, {"start": booking.start, "end": booking.end})
           for booking in snapshot.bookings):
        return "An academic booking already uses this lab."
    if any(request["id"] != exclude and request["room_id"] == room_id and request["status"] in ACTIVE_LABS
           and _overlaps(window, {key: _clock(request[key]) for key in ("start", "end")})
           for request in labs["requests"]):
        return "An approved allocation already uses this lab."
    return None


def _lab_reason(labs, snapshot, lab, start, end, record):
    if record["attendees"] > lab["capacity"]:
        return f"Capacity is {lab['capacity']}, below the requested {record['attendees']}."
    if record["feature"] != "Any" and record["feature"] not in lab["features"]:
        return f"{record['feature']} is unavailable in {lab['label']}."
    return _lab_conflict(labs, snapshot, lab["id"], start, end, exclude=record["id"])


def _lab_request(labs, data, snapshot):
    requested = _select(labs["catalog"], data.get("room_id"), "lab")
    start, end = (_time_input(data.get(field), snapshot.as_of) for field in ("start", "end"))
    require(snapshot.as_of <= start < end <= snapshot.as_of + timedelta(days=14),
            "Choose a future booking within the next 14 demo days.")
    require(start.date() == end.date(), "Choose a booking within one calendar day.")
    require(len(labs["requests"]) < 300, "This replay reached its lab request limit.")
    record = {
        "id": f"LAB-REQ-{len(labs['requests']) + 1:03d}", "version": 1,
        "room_id": requested["id"], "start": start.isoformat(), "end": end.isoformat(),
        "attendees": _number(data, "attendees", 1, 100),
        "feature": _value({"feature": data.get("feature", "Any")}, "feature",
                          {"Any", "Computers", "Projector", "Electronics"}),
        "status": "pending", "options": [],
        "review_expires": (snapshot.as_of + HOLD).isoformat(),
    }
    preferred_reason = _lab_reason(labs, snapshot, requested, start, end, record)
    ordered = sorted(labs["catalog"], key=lambda lab: (lab["id"] != requested["id"], lab["id"]))
    for delay in (0, 30, 60, 90):
        offset = timedelta(minutes=delay)
        shifted_start, shifted_end = start + offset, end + offset
        if shifted_end.date() != start.date() or shifted_end > snapshot.as_of + timedelta(days=14):
            break
        for lab in ordered:
            if not _lab_reason(labs, snapshot, lab, shifted_start, shifted_end, record):
                record["options"].append({
                    "id": f"{record['id']}-O{len(record['options']) + 1}", "room_id": lab["id"],
                    "label": lab["label"], "start": shifted_start.isoformat(), "end": shifted_end.isoformat(),
                })
            if len(record["options"]) == 3:
                break
        if len(record["options"]) == 3:
            break
    if record["options"]:
        record["reason"] = preferred_reason or "Suitable allocation awaiting coordinator review."
    else:
        record.update(status="unavailable", reason=preferred_reason or "No suitable allocation in the preview window.")
    labs["requests"].append(record)
    return _reply("Lab request staged" if record["options"] else "Lab capacity unavailable",
                  record["reason"], record["id"])


def _lab_booking(record, snapshot, status):
    if (record["room_id"] in {group.room_id for group in snapshot.groups}
            and _clock(record["end"]).date() == snapshot.start.date()):
        return {"id": record["id"], "room_id": record["room_id"], "start": record["start"],
                "end": record["end"], "status": status}
    return None


def _lab_update(labs, data, snapshot, action):
    record = _select(labs["requests"], data.get("id"), "lab request")
    require(type(data.get("version")) is int and data["version"] == record["version"],
            "This lab review changed. Reload before continuing.")
    if action == "lab_cancel":
        require(record["status"] == "booked" and snapshot.as_of < _clock(record["end"]),
                "Choose a current lab allocation to cancel.")
        record.update(status="cancel_pending", version=record["version"] + 1, options=[],
                      review_expires=(snapshot.as_of + HOLD).isoformat(), reason="Release awaiting coordinator review.")
        return _reply("Lab release staged", record["reason"], record["id"])

    require(record["status"] in {"pending", "cancel_pending"} and snapshot.as_of < _clock(record["review_expires"]),
            "This lab review is closed or expired.")
    decision = _value(data, "decision", {"approve", "decline"})
    cancelling = record["status"] == "cancel_pending"
    if decision == "decline":
        record.update(status="booked" if cancelling else "declined", version=record["version"] + 1,
                      reason="Coordinator declined the current proposal.", options=[])
        return _reply("Lab proposal declined", record["reason"], record["id"])
    if cancelling:
        record.update(status="cancelled", version=record["version"] + 1, reason="Lab allocation released.", options=[])
        return _reply("Lab allocation released", record["reason"], record["id"],
                      _lab_booking(record, snapshot, "cancelled"))

    choice_id = data.get("option_id") or record["options"][0]["id"]
    option = _select(record["options"], choice_id, "allocation option")
    lab = _select(labs["catalog"], option["room_id"], "lab")
    start, end = (_clock(option[field]) for field in ("start", "end"))
    require(snapshot.as_of <= start, "The proposed lab time already started.")
    reason = _lab_reason(labs, snapshot, lab, start, end, record)
    require(reason is None, reason or "Lab availability changed.")
    record.update(room_id=lab["id"], start=option["start"], end=option["end"],
                  status="booked", version=record["version"] + 1, options=[],
                  reason=f"Coordinator approved {lab['label']}.")
    return _reply("Lab allocation approved", record["reason"], record["id"],
                  _lab_booking(record, snapshot, "scheduled"))


def _allocate_library(library, now):
    requests = library["requests"]
    for request in requests:
        time_limit = request.get("hold_until") if request["status"] == "held" else request.get("occupancy_until")
        if request["status"] in ACTIVE_SEATS and time_limit and _clock(time_limit) <= now:
            request["status"] = "expired"
    occupied = {request["seat_id"]: request for request in requests if request["status"] in ACTIVE_SEATS}
    available = {
        seat["id"]: seat for seat in library["seats"]
        if (not seat["blocked_until"] or _clock(seat["blocked_until"]) <= now) and seat["id"] not in occupied
    }
    offered = []
    # Returning to the head of the queue after a protected-seat transfer lets
    # another eligible request receive the newly released general seat.
    while available:
        for request in requests:
            if request["status"] != "queued":
                continue
            seat = next((candidate for candidate in available.values()
                         if candidate["zone"] == request["zone"] and candidate["protected"] == request["protected"]),
                        None)
            if seat is None:
                continue
            previous = next((active for active in occupied.values() if active["requester"] == request["requester"]), None)
            if previous is not None:
                if not request["protected"] or previous["protected"]:
                    continue
                previous["status"] = "released"
                old_seat = _select(library["seats"], previous["seat_id"], "seat")
                occupied.pop(old_seat["id"])
                available[old_seat["id"]] = old_seat
            request.update(status="held", seat_id=seat["id"], hold_until=(now + HOLD).isoformat())
            occupied[seat["id"]] = request
            available.pop(seat["id"])
            offered.append(request["id"])
            break
        else:
            break

    for seat in library["seats"]:
        if seat["id"] in occupied:
            seat["status"] = occupied[seat["id"]]["status"]
        else:
            seat["status"] = "available" if seat["id"] in available else "reserved"
    return offered


def _library(library, data, now, action):
    _allocate_library(library, now)
    requests = library["requests"]
    if action == "library_request":
        zone = _value(data, "zone", {"Quiet", "Group"})
        protected = _boolean(data, "protected")
        require(len(requests) < 300, "This replay reached its library request limit.")
        busy = {request["requester"] for request in requests if request["status"] in ACTIVE_SEATS | {"queued"}}
        requester = data.get("requester")
        if requester is None:
            requester = next((f"DEMO-{number:02d}" for number in range(1, 25)
                              if f"DEMO-{number:02d}" not in busy), None)
        require(isinstance(requester, str) and DEMO_REQUESTERS.fullmatch(requester),
                "Choose an available synthetic requester from DEMO-01 to DEMO-24.")
        matching = [request for request in requests if request["requester"] == requester
                    and request["status"] in ACTIVE_SEATS | {"queued"}]
        require(not matching or len(matching) == 1 and matching[0]["status"] in ACTIVE_SEATS
                and protected and not matching[0]["protected"],
                "This requester already has a live seat request.")
        request = {"id": f"LIB-REQ-{len(requests) + 1:03d}", "requester": requester, "zone": zone,
                   "protected": protected, "status": "queued", "seat_id": None, "hold_until": None}
        requests.append(request)
        _allocate_library(library, now)
        if request["status"] == "held":
            return _reply("Library seat held", f"{request['seat_id']} is held for ten simulated minutes.", request["id"])
        return _reply("Library waitlist joined", f"Waiting for eligible capacity in the {zone.lower()} zone.", request["id"])

    request = _select(requests, data.get("id"), "seat request")
    if action == "library_check_in":
        require(request["status"] == "held", "Check in during a current seat hold.")
        request.update(status="checked_in", occupancy_until=(now + timedelta(hours=1)).isoformat())
        _allocate_library(library, now)
        return _reply("Library check-in verified", f"{request['seat_id']} is checked in.", request["id"])
    require(request["status"] in ACTIVE_SEATS | {"queued"}, "This request has no active seat or waitlist place.")
    request["status"] = "released"
    assigned = _allocate_library(library, now)
    detail = f"{request['seat_id']} released." if request["seat_id"] else "Waitlist place released."
    if assigned:
        detail += f" Eligible capacity offered to {', '.join(assigned)}."
    return _reply("Library request released", detail, request["id"])


def _active_items(request):
    return [item for item in request["item_ids"] if item not in request["returns"]]


def _allocate_sports(sports, now):
    for request in sports["requests"]:
        if request["status"] == "reserved" and _clock(request["hold_until"]) <= now:
            request["status"] = "expired"
    in_use = {item: request["status"] for request in sports["requests"] if request["status"] in ACTIVE_STOCK
              for item in _active_items(request)}
    for request in sports["requests"]:
        if request["status"] != "queued":
            continue
        ready = [item["id"] for item in sports["items"] if item["type"] == request["type"]
                 and item["condition"] == "ready" and item["id"] not in in_use]
        if len(ready) >= request["quantity"]:
            chosen = ready[:request["quantity"]]
            request.update(status="reserved", item_ids=chosen, hold_until=(now + HOLD).isoformat())
            in_use.update(dict.fromkeys(chosen, "reserved"))
    for item in sports["items"]:
        item["status"] = "inspection" if item["condition"] == "inspection" else in_use.get(item["id"], "available")


def _sports(sports, data, now, action):
    _allocate_sports(sports, now)
    requests = sports["requests"]
    if action == "sports_request":
        require(len(requests) < 300, "This replay reached its sports request limit.")
        kind = _value(data, "type", SPORTS)
        request = {"id": f"SPORT-REQ-{len(requests) + 1:03d}", "type": kind,
                   "quantity": _number(data, "quantity", 1, SPORTS[kind][2]), "status": "queued",
                   "item_ids": [], "returns": {}, "hold_until": None}
        requests.append(request)
        _allocate_sports(sports, now)
        if request["status"] == "reserved":
            return _reply("Sports equipment reserved", f"Ready for pickup: {', '.join(request['item_ids'])}.",
                          request["id"])
        return _reply("Sports request queued", "Inventory is committed or under inspection.", request["id"])
    if action == "sports_inspect":
        item = _select(sports["items"], data.get("item"), "equipment item")
        require(item["condition"] == "inspection", "Only quarantined items need inspection clearance.")
        item["condition"] = "ready"
        _allocate_sports(sports, now)
        return _reply("Inspection cleared", f"{item['id']} rejoined usable inventory.", item["id"])

    request = _select(requests, data.get("id"), "equipment request")
    if action == "sports_checkout":
        require(request["status"] == "reserved", "Pick up equipment from a current reservation.")
        request["status"] = "checked_out"
        result = _reply("Sports checkout verified", ", ".join(request["item_ids"]), request["id"])
    elif action == "sports_cancel":
        require(request["status"] in {"reserved", "queued"}, "Only a reservation or waitlist request can be cancelled.")
        request["status"] = "cancelled"
        result = _reply("Sports request cancelled", "Inventory and queue were updated.", request["id"])
    else:
        condition = _value(data, "condition", {"good", "damaged"})
        item_id = data.get("item")
        require(request["status"] == "checked_out" and item_id in _active_items(request),
                "Choose an item still checked out on this request.")
        item = _select(sports["items"], item_id, "equipment item")
        request["returns"][item_id] = condition
        if condition == "damaged":
            item["condition"] = "inspection"
        if not _active_items(request):
            request["status"] = "returned"
        detail = "Marked for inspection and removed from available inventory." if condition == "damaged" else "Returned to usable inventory."
        result = _reply("Sports return recorded", f"{item_id}: {detail}", request["id"])
    _allocate_sports(sports, now)
    return result


def apply_operation(state: dict, action: str, data: dict, snapshot: Snapshot) -> dict:
    """Apply a single operation to the caller's transaction-local state."""
    now = _clock(state["clock"])
    if action == "lab_request":
        return _lab_request(state["labs"], data, snapshot)
    if action in {"lab_review", "lab_cancel"}:
        return _lab_update(state["labs"], data, snapshot, action)
    if action in {"library_request", "library_check_in", "library_release"}:
        return _library(state["library"], data, now, action)
    if action in {"sports_request", "sports_checkout", "sports_return", "sports_inspect", "sports_cancel"}:
        return _sports(state["sports"], data, now, action)
    if action in {"vehicle_entry", "vehicle_exit", "overflow_review"}:
        try:
            return move_vehicle(state["mobility"], action, data, now)
        except MobilityError as error:
            raise OperationsError(str(error)) from error
    if action == "operations_advance":
        require(now < when(13, 15) + timedelta(days=14), "The contextual clock reached the demo limit.")
        now += HOLD
        state["clock"] = now.isoformat()
        _allocate_library(state["library"], now)
        _allocate_sports(state["sports"], now)
        move_vehicle(state["mobility"], "advance", {}, now)
        return _reply("Contextual clock advanced", "Checked seat holds, inventory reservations and the overflow window.",
                      "operations-clock")
    raise OperationsError("This campus operation is not available.")

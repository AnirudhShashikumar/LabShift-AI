"""Synthetic parking ledger adapted from MARTIAN prototype/scenario.py."""

from __future__ import annotations

from datetime import datetime, timedelta
import re


class MobilityError(ValueError):
    """A mobility action requires updated evidence or staff review."""


DEMO_ID = re.compile(r"SIM-(CAR|BIKE)-\d{3}")


def _require(condition, reason):
    if not condition:
        raise MobilityError(reason)


def initial_mobility(now):
    bays = [
        {"id": "C-01", "kind": "Car", "policy": "General", "vehicle_id": "SIM-CAR-001"},
        {"id": "C-02", "kind": "Car", "policy": "General", "vehicle_id": None},
        {"id": "C-03", "kind": "Car", "policy": "Accessible", "vehicle_id": None},
        {"id": "C-04", "kind": "Car", "policy": "Reserved", "vehicle_id": None},
        {"id": "OV-01", "kind": "Car", "policy": "Overflow", "vehicle_id": None},
        {"id": "B-01", "kind": "Bike", "policy": "General", "vehicle_id": None},
        {"id": "B-02", "kind": "Bike", "policy": "General", "vehicle_id": None},
    ]
    return {
        "bays": bays,
        "vehicles": [{"id": "SIM-CAR-001", "kind": "Car", "accessible": False,
                      "status": "parked", "bay_id": "C-01", "entered": now.isoformat(), "exited": None}],
        "version": 1,
        "overflow": None,
        "overflow_closes_at": (now + timedelta(minutes=45)).isoformat(),
    }


def _free_bays(state, kind, policy):
    return sorted((bay for bay in state["bays"] if bay["kind"] == kind and bay["policy"] == policy
                   and bay["vehicle_id"] is None), key=lambda bay: bay["id"])


def _waiting(state, kind, accessible):
    return [vehicle for vehicle in state["vehicles"] if vehicle["kind"] == kind and vehicle["status"] == "waiting"
            and vehicle["accessible"] == accessible]


def _park(vehicle, bay):
    _require(vehicle["status"] == "waiting" and bay["vehicle_id"] is None and vehicle["kind"] == bay["kind"],
             "Vehicle eligibility or bay capacity changed.")
    bay["vehicle_id"] = vehicle["id"]
    vehicle.update(status="parked", bay_id=bay["id"])


def _allocate_bays(state):
    assignments = []
    for kind, accessible, policy in (("Car", True, "Accessible"), ("Car", False, "General"), ("Bike", False, "General")):
        for vehicle, bay in zip(_waiting(state, kind, accessible), _free_bays(state, kind, policy)):
            _park(vehicle, bay)
            assignments.append(f"{vehicle['id']} → {bay['id']}")
    return assignments


def _overflow_target(state, now):
    queued = [vehicle for vehicle in _waiting(state, "Car", False) if not vehicle.get("overflow_declined")]
    bays = _free_bays(state, "Car", "Overflow")
    if queued and bays and not _free_bays(state, "Car", "General"):
        if now < datetime.fromisoformat(state["overflow_closes_at"]):
            return queued[0], bays[0]
    return None


def _review_projection(state, now):
    target = _overflow_target(state, now)
    prior = state["overflow"]
    if target is None:
        if prior and prior["status"] == "pending":
            prior["status"] = ("expired" if now >= datetime.fromisoformat(state["overflow_closes_at"])
                               else "invalidated")
        return
    vehicle, bay = target
    if prior and (prior["status"], prior["version"], prior["vehicle_id"], prior["bay_id"]) == (
        "pending", state["version"], vehicle["id"], bay["id"]
    ):
        return
    state["overflow"] = {
        "id": f"OV-REVIEW-{state['version']:03d}", "status": "pending", "version": state["version"],
        "vehicle_id": vehicle["id"], "bay_id": bay["id"],
        "reason": "General car bays are full. The first eligible vehicle can use overflow after staff review.",
    }


def _vehicle_id(state, kind, requested):
    existing = {vehicle["id"] for vehicle in state["vehicles"]}
    if requested is not None:
        _require(isinstance(requested, str) and DEMO_ID.fullmatch(requested)
                 and requested.startswith(f"SIM-{kind.upper()}-"),
                 "Use a synthetic vehicle ID matching its vehicle class.")
        _require(requested not in existing, "This synthetic gate ID is already in the replay.")
        return requested
    return next(f"SIM-{kind.upper()}-{index:03d}" for index in range(1, 1000)
                if f"SIM-{kind.upper()}-{index:03d}" not in existing)


def _entry(state, data, now):
    kind = data.get("kind")
    accessible = data.get("accessible", False)
    _require(kind in ("Car", "Bike") and isinstance(accessible, bool), "Choose a supported vehicle type and eligibility.")
    _require(not accessible or kind == "Car", "This replay models accessible car bays.")
    _require(len(state["vehicles"]) < 300, "This replay reached its gate event limit.")
    vehicle_id = _vehicle_id(state, kind, data.get("vehicle_id"))
    vehicle = {"id": vehicle_id, "kind": kind, "accessible": accessible, "status": "waiting", "bay_id": None,
               "entered": now.isoformat(), "exited": None}
    state["vehicles"].append(vehicle)
    state["version"] += 1
    _allocate_bays(state)
    _review_projection(state, now)
    if vehicle["status"] == "parked":
        detail = f"{vehicle_id} assigned {vehicle['bay_id']} under the current eligibility rule."
        return {"title": "Parking assignment verified", "detail": detail, "entity": vehicle_id}
    proposal = state["overflow"]
    if proposal and proposal["status"] == "pending" and proposal["vehicle_id"] == vehicle_id:
        detail = f"{vehicle_id} is waiting. {proposal['bay_id']} requires an attendant decision."
    else:
        detail = f"{vehicle_id} is waiting for eligible capacity."
    return {"title": "Vehicle entry recorded", "detail": detail, "entity": vehicle_id}


def _exit(state, data, now):
    vehicle = next((record for record in state["vehicles"] if record["id"] == data.get("id")), None)
    _require(vehicle and vehicle["status"] == "parked", "Choose a currently parked vehicle to record its exit.")
    bay = next((item for item in state["bays"] if item["id"] == vehicle["bay_id"]), None)
    _require(bay and bay["vehicle_id"] == vehicle["id"], "Vehicle and bay ledgers disagree.")
    bay["vehicle_id"] = None
    vehicle.update(status="departed", exited=now.isoformat(), bay_id=None)
    state["version"] += 1
    assigned = _allocate_bays(state)
    _review_projection(state, now)
    detail = f"{vehicle['id']} exited and {bay['id']} opened."
    if assigned:
        detail += f" Queued assignments: {', '.join(assigned)}."
    return {"title": "Vehicle exit verified", "detail": detail, "entity": vehicle["id"]}


def _review(state, data, now):
    proposal = state["overflow"]
    decision = data.get("decision")
    _require(decision in ("approve", "decline"), "Choose approve or decline.")
    _require(proposal and proposal["status"] == "pending" and proposal["id"] == data.get("id")
             and type(data.get("version")) is int and proposal["version"] == data["version"] == state["version"],
             "Overflow evidence changed. Review the current proposal.")
    target = _overflow_target(state, now)
    _require(target and target[0]["id"] == proposal["vehicle_id"] and target[1]["id"] == proposal["bay_id"],
             "The overflow vehicle, bay or review window changed.")
    vehicle, bay = target
    state["version"] += 1
    if decision == "approve":
        _park(vehicle, bay)
        proposal["status"] = "verified"
        title = "Overflow assignment verified"
        detail = f"The attendant approved {bay['id']} for {vehicle['id']}. Accessible and reserved bays stay protected."
    else:
        vehicle["overflow_declined"] = True
        proposal["status"] = "declined"
        title = "Overflow proposal declined"
        detail = f"{vehicle['id']} remains in the regular waitlist."
    proposal["reason"] = detail
    _review_projection(state, now)
    return {"title": title, "detail": detail, "entity": vehicle["id"]}


def move_vehicle(state, action, data, now):
    if action == "vehicle_entry":
        return _entry(state, data, now)
    if action == "vehicle_exit":
        return _exit(state, data, now)
    if action == "overflow_review":
        return _review(state, data, now)
    if action == "advance":
        _review_projection(state, now)
        return {"title": "Parking window checked", "detail": "Current bay assignments retained.", "entity": "parking"}
    raise MobilityError("This mobility operation is unavailable.")

import pytest

from labshift.operations import OperationsError, apply_operation, initial_operations
from labshift.scenario import Event, apply_event, fixture


def invoke(state, action, snapshot=None, **fields):
    return apply_operation(state, action, fields, snapshot or fixture())


def submit_lab(state, snapshot, **fields):
    return invoke(
        state, "lab_request", snapshot,
        **({"room_id": "lab-a", "start": "14:00", "end": "15:00", "attendees": 20} | fields),
    )


def review_lab(state, request, snapshot, decision="approve", **fields):
    return invoke(state, "lab_review", snapshot, id=request["id"], version=request["version"],
                  decision=decision, **fields)


def test_authoritative_academic_conflict_and_alternative_lab():
    state, snapshot = initial_operations(), fixture()
    submit_lab(state, snapshot)
    request = state["labs"]["requests"][0]
    assert "academic booking" in request["reason"].lower()
    assert all(option["room_id"] != "lab-a" for option in request["options"])
    outcome = review_lab(state, request, snapshot)
    assert request["room_id"] == "lab-c" and request["status"] == "booked"
    assert "booking" not in outcome


def test_modeled_lab_approval_and_cancel_are_versioned():
    state = initial_operations()
    snapshot = apply_event(fixture(), Event.CANCEL)
    submit_lab(state, snapshot)
    request = state["labs"]["requests"][0]
    late_approval = dict(request)
    result = review_lab(state, request, snapshot)
    assert result["booking"]["room_id"] == "lab-a"
    assert result["booking"]["status"] == "scheduled"
    with pytest.raises(OperationsError, match="changed"):
        review_lab(state, late_approval, snapshot)

    invoke(state, "lab_cancel", snapshot, id=request["id"], version=request["version"])
    assert request["status"] == "cancel_pending"
    assert review_lab(state, request, snapshot)["booking"]["status"] == "cancelled"


def test_conflict_is_rechecked_at_lab_approval_time():
    state = initial_operations()
    snapshot = apply_event(fixture(), Event.CANCEL)
    submit_lab(state, snapshot)
    before = state["labs"]["requests"][0]
    with pytest.raises(OperationsError, match="academic booking"):
        review_lab(state, before, apply_event(snapshot, Event.REBOOK), option_id=before["options"][0]["id"])


def test_contextual_future_booking_stays_out_of_energy_snapshot():
    state, snapshot = initial_operations(), fixture()
    submit_lab(state, snapshot, start="2026-12-13T14:00:00+05:30", end="2026-12-13T15:00:00+05:30")
    request = state["labs"]["requests"][0]
    assert "booking" not in review_lab(state, request, snapshot)


def test_library_fifo_check_in_and_protected_seat_transfer():
    state = initial_operations()
    first = invoke(state, "library_request", zone="Quiet", requester="DEMO-01")
    second = invoke(state, "library_request", zone="Quiet", requester="DEMO-02")
    third = invoke(state, "library_request", zone="Quiet", requester="DEMO-03")
    lookup = {request["id"]: request for request in state["library"]["requests"]}
    assert lookup[first["entity"]]["seat_id"] == "Q10"
    assert lookup[second["entity"]]["status"] == lookup[third["entity"]]["status"] == "queued"
    invoke(state, "library_check_in", id=first["entity"])
    assert lookup[first["entity"]]["status"] == "checked_in"
    move = invoke(state, "library_request", zone="Quiet", requester="DEMO-01", protected=True)
    assert state["library"]["requests"][-1]["id"] == move["entity"]
    assert state["library"]["requests"][-1]["seat_id"] == "Q11"
    assert lookup[first["entity"]]["status"] == "released"
    assert lookup[second["entity"]]["seat_id"] == "Q10"
    assert lookup[third["entity"]]["status"] == "queued"
    invoke(state, "library_release", id=second["entity"])
    assert lookup[third["entity"]]["seat_id"] == "Q10"


def test_contextual_hold_expiry_uses_queue_order():
    state, snapshot = initial_operations(), fixture()
    first = invoke(state, "library_request", snapshot, zone="Quiet")
    second = invoke(state, "library_request", snapshot, zone="Quiet")
    outcome = invoke(state, "operations_advance", snapshot)
    requests = {request["id"]: request for request in state["library"]["requests"]}
    assert requests[first["entity"]]["status"] == "expired"
    assert requests[second["entity"]]["seat_id"] == "Q10"
    assert "booking" not in outcome
    assert snapshot.epoch == fixture().epoch


def test_sports_returns_quarantine_and_clear_inventory():
    state = initial_operations()
    booking = invoke(state, "sports_request", type="ball", quantity=3)
    request_id = booking["entity"]
    waiting = invoke(state, "sports_request", type="ball", quantity=3)
    request, queued = state["sports"]["requests"]
    assert queued["id"] == waiting["entity"] and queued["status"] == "queued"
    with pytest.raises(OperationsError, match="still checked out"):
        invoke(state, "sports_return", id=request_id, item="BAL-01", condition="good")
    invoke(state, "sports_checkout", id=request_id)
    invoke(state, "sports_return", id=request_id, item="BAL-01", condition="damaged")
    invoke(state, "sports_return", id=request_id, item="BAL-02", condition="good")
    invoke(state, "sports_return", id=request_id, item="BAL-03", condition="good")
    assert request["status"] == "returned" and queued["status"] == "queued"
    ball = next(item for item in state["sports"]["items"] if item["id"] == "BAL-01")
    assert ball["condition"] == ball["status"] == "inspection"
    invoke(state, "sports_inspect", item="BAL-01")
    assert ball["condition"] == "ready" and queued["status"] == "reserved"


def test_parking_overflow_rechecks_approval_and_protects_accessibility():
    state = initial_operations()
    normal = invoke(state, "vehicle_entry", kind="Car")
    waiting = invoke(state, "vehicle_entry", kind="Car")
    mobility = state["mobility"]
    first_proposal = dict(mobility["overflow"])
    assert first_proposal["status"] == "pending"
    assert first_proposal["vehicle_id"] == waiting["entity"]
    current_bays = {bay["id"]: bay for bay in mobility["bays"]}
    assert current_bays["C-02"]["vehicle_id"] == normal["entity"]
    assert current_bays["C-03"]["vehicle_id"] is current_bays["C-04"]["vehicle_id"] is None
    accessible = invoke(state, "vehicle_entry", kind="Car", accessible=True)
    with pytest.raises(OperationsError, match="evidence changed"):
        invoke(state, "overflow_review", id=first_proposal["id"], version=first_proposal["version"], decision="approve")
    latest = mobility["overflow"]
    outcome = invoke(state, "overflow_review", id=latest["id"], version=latest["version"], decision="approve")
    assert "booking" not in outcome
    assert current_bays["C-03"]["vehicle_id"] == accessible["entity"]
    assert current_bays["OV-01"]["vehicle_id"] == waiting["entity"]
    assert mobility["overflow"]["status"] == "verified"
    invoke(state, "vehicle_exit", id=waiting["entity"])
    assert current_bays["OV-01"]["vehicle_id"] is None


def test_general_bay_vacancy_serves_queue_before_overflow():
    state = initial_operations()
    invoke(state, "vehicle_entry", kind="Car")
    waiting = invoke(state, "vehicle_entry", kind="Car")
    proposal = state["mobility"]["overflow"]
    invoke(state, "vehicle_exit", id="SIM-CAR-001")
    with pytest.raises(OperationsError, match="evidence changed"):
        invoke(state, "overflow_review", id=proposal["id"], version=proposal["version"], decision="approve")
    current = next(vehicle for vehicle in state["mobility"]["vehicles"] if vehicle["id"] == waiting["entity"])
    assert current["bay_id"] == "C-01"
    assert state["mobility"]["overflow"]["status"] == "invalidated"

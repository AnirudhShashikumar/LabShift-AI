from copy import deepcopy

import pytest

from labshift.domain import Snapshot
from labshift.engine import baseline_schedule, energy_wmin, solve
from labshift.policy_benchmark import compare_policies
from labshift.scenario import Event, GROUP_ID, apply_event, fixture
from labshift.validator import validate


def cancelled(active_w=2400):
    return apply_event(fixture(active_w), Event.CANCEL)


@pytest.mark.parametrize(
    ("power_w", "expected"),
    [(2400, (3.6, 1.6, 2.0, 55.6)), (2000, (3.0, 1.4, 1.6, 53.3))],
)
def test_canonical_energy_comes_from_power_and_slots(power_w, expected):
    snapshot = cancelled(power_w)
    decision = solve(snapshot)
    assert decision["status"] == "OPTIMAL"
    keys = ("baseline_kwh", "optimized_kwh", "savings_kwh", "reduction_percent")
    assert tuple(decision[key] for key in keys) == expected
    assert decision["plan"][GROUP_ID] == ["standby"] * 4 + ["active"] * 2
    assert decision["plan"]["lab-a-essential"] == ["active"] * 6
    assert validate(snapshot, decision["plan"], epoch=snapshot.epoch)["passed"]


@pytest.mark.parametrize("event", [Event.REBOOK, Event.OCCUPANCY, Event.STALE, Event.PROTECT, Event.METER_GAP])
def test_source_changes_protect_affected_capacity(event):
    initial = cancelled()
    pending = solve(initial)
    updated = apply_event(initial, event)
    result = solve(updated)
    assert result["savings_kwh"] == 0
    stale = validate(updated, pending["plan"], epoch=initial.epoch)
    assert not stale["passed"]
    assert next(check for check in stale["checks"] if check["code"] == "VERSION")["passed"] is False
    assert any(not check["passed"] and check["code"] != "VERSION" for check in stale["checks"])


def test_independent_check_rejects_protected_equipment_and_readiness():
    snapshot = cancelled()
    known_good = solve(snapshot)["plan"]
    suspect = deepcopy(known_good)
    suspect[GROUP_ID][4] = "standby"
    suspect["lab-a-essential"][0] = "standby"
    check = validate(snapshot, suspect)
    assert not check["passed"]
    assert {row["code"] for row in check["checks"] if not row["passed"]} >= {"BOOKING_SERVICE", "SCOPE"}


def test_timing_and_startup_change_result():
    packet = cancelled().model_dump()
    packet["groups"][0]["min_standby"] = 5
    no_complete_window = Snapshot.model_validate(packet)
    assert solve(no_complete_window)["savings_kwh"] == 0
    forged = baseline_schedule(no_complete_window)
    forged[GROUP_ID][0:4] = ["standby"] * 4
    assert not validate(no_complete_window, forged)["passed"]

    packet["groups"][0].update(min_standby=1, startup_wmin=60_000)
    startup = Snapshot.model_validate(packet)
    decision = solve(startup)
    assert decision["optimized_kwh"] == 2.6
    assert decision["savings_kwh"] == 1.0
    assert energy_wmin(startup, decision["plan"]) == 156_000


def test_optimizer_never_publishes_plan_without_solver_incumbent():
    decision = solve(cancelled(), timeout_seconds=0)
    assert decision["status"] == "UNKNOWN"
    assert decision["plan"] is None
    assert decision["savings_kwh"] == 0


def test_guarded_rules_can_tie_the_optimizer():
    packet = cancelled().model_dump()
    packet["groups"][0]["min_standby"] = 3
    snapshot = Snapshot.model_validate(packet)
    rows = {item["policy"]: item for item in compare_policies(snapshot)}
    assert rows["Fixed current plan"]["savings_kwh"] == 0.0
    assert rows["Guarded timetable rule"]["savings_kwh"] == rows["CP-SAT"]["savings_kwh"] == 2.0
    assert rows["Guarded occupancy rule"]["savings_kwh"] == 2.0
    assert all(item["passed"] for item in rows.values())

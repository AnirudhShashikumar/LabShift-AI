"""Teaching Lab A fixtures, adapted from MARTIAN's replay/event design.

The original CampusFlow prototype/scenario.py structured room status,
scoped fixture IDs, and shift events. This derivative introduces timed
academic revisions, equipment power and as-of energy input streams.
"""

from datetime import datetime, timedelta
from enum import StrEnum
from zoneinfo import ZoneInfo

from .domain import Booking, Group, MeterReading, Observation, Snapshot, Weather, Workload

ZONE = ZoneInfo("Asia/Kolkata")
GROUP_ID = "lab-a-workstations"
ROOM_ID = "lab-a"
TARIFF_INR = 8.0


class Event(StrEnum):
    CANCEL = "cancel"
    REBOOK = "rebook"
    OCCUPANCY = "occupancy"
    STALE = "stale"
    PROTECT = "protect"
    CONFIRM_VACANCY = "confirm_vacancy"
    METER_GAP = "meter_gap"
    WEATHER_GAP = "weather_gap"
    OBSERVE_OUTCOME = "observe_outcome"


EVENT_TITLES = {
    Event.CANCEL: "14:00 class cancelled",
    Event.REBOOK: "Replacement class restored",
    Event.OCCUPANCY: "Unexpected occupancy reported",
    Event.STALE: "Occupancy feed went stale",
    Event.PROTECT: "Protected equipment workload added",
    Event.CONFIRM_VACANCY: "Operator confirmed vacancy",
    Event.METER_GAP: "Meter mapping unavailable",
    Event.WEATHER_GAP: "Weather forecast unavailable",
    Event.OBSERVE_OUTCOME: "Simulated outcome recorded",
}


def when(hour: int, minute: int = 0) -> datetime:
    return datetime(2026, 12, 12, hour, minute, tzinfo=ZONE)


def fixture(active_w: int = 2400, variant: str = "standard") -> Snapshot:
    origin = when(13, 15)
    coordinated = variant == "multi-room"
    second = Group(id="lab-b-workstations", label="Teaching Lab B workstations", room_id="lab-b",
                   active_w=1600, standby_w=300, controllable=True)
    return Snapshot(
        as_of=origin,
        start=when(14),
        end=when(15, 30),
        epoch=1,
        variant=variant,
        max_startups_per_slot=1 if coordinated else None,
        groups=(
            Group(id=GROUP_ID, label="Teaching Lab A workstations", room_id=ROOM_ID,
                  active_w=active_w, standby_w=400, controllable=True),
            Group(id="lab-a-essential", label="Network and essential services", room_id=ROOM_ID,
                  active_w=350, standby_w=350, controllable=False),
            second,
        ),
        bookings=(
            Booking(id="lab-a-1400", room_id=ROOM_ID, start=when(14), end=when(15),
                    prep_minutes=30, status="scheduled", revision=1, known_at=when(12)),
            Booking(id="lab-a-1530", room_id=ROOM_ID, start=when(15, 30), end=when(16, 30),
                    prep_minutes=30, status="scheduled", revision=1, known_at=when(12)),
            Booking(id="lab-b-1400", room_id="lab-b", start=when(14), end=when(15),
                    prep_minutes=30, status="cancelled" if coordinated else "scheduled",
                    revision=1, known_at=when(12)),
            Booking(id="lab-b-1530", room_id="lab-b", start=when(15, 30), end=when(16, 30),
                    prep_minutes=30, status="scheduled", revision=1, known_at=when(12)),
        ),
        occupancy=tuple(Observation(room_id=room, state="vacant", observed_at=when(13, 14))
                        for room in (ROOM_ID, "lab-b")),
        meter_valid=True,
        weather_valid=True,
        comparison_groups=(GROUP_ID, second.id) if coordinated else (GROUP_ID,),
        meter_readings=tuple(
            MeterReading(group_id=group_id, start=origin - timedelta(minutes=15 * i),
                         end=origin - timedelta(minutes=15 * (i - 1)), wh=watts / 4,
                         known_at=origin - timedelta(minutes=15 * (i - 1)))
            for group_id, watts in ((GROUP_ID, active_w), (second.id, second.active_w))
            for i in range(4, 0, -1)
        ),
        weather=(
            Weather(issued_at=when(12), target_at=when(14), temperature_c=26.2, humidity_pct=54),
            Weather(issued_at=when(12), target_at=when(15), temperature_c=26.9, humidity_pct=53),
        ),
    )


def apply_event(snapshot: Snapshot, event: Event) -> Snapshot:
    data = snapshot.model_dump()
    next_time = {
        Event.CANCEL: when(13, 25),
        Event.REBOOK: when(13, 28),
        Event.OCCUPANCY: when(13, 29),
        Event.STALE: when(13, 40),
        Event.PROTECT: when(13, 29),
        Event.CONFIRM_VACANCY: snapshot.start,
        Event.METER_GAP: when(13, 29),
        Event.WEATHER_GAP: when(13, 29),
    }[event]
    now = max(next_time, snapshot.as_of)
    data.update(as_of=now, epoch=snapshot.epoch + 1)
    if event in {Event.CANCEL, Event.REBOOK}:
        target_status = "cancelled" if event == Event.CANCEL else "scheduled"
        data["bookings"] = [
            {**booking.model_dump(), "status": target_status, "revision": booking.revision + 1,
             "known_at": when(13, 20) if event == Event.CANCEL and snapshot.as_of <= when(13, 20) else now}
            if booking.id == "lab-a-1400" else booking.model_dump()
            for booking in snapshot.bookings
        ]
    views = {item.room_id: item for item in snapshot.occupancy}
    operational_rooms = (ROOM_ID, "lab-b") if snapshot.variant == "multi-room" else (ROOM_ID,)
    if event == Event.CANCEL:
        for room in operational_rooms:
            if room in views and views[room].state == "vacant":
                views[room] = Observation(room_id=room, state="vacant", observed_at=now - timedelta(minutes=1))
    elif event == Event.OCCUPANCY:
        views[ROOM_ID] = Observation(room_id=ROOM_ID, state="occupied", observed_at=now)
    elif event == Event.CONFIRM_VACANCY:
        for room in operational_rooms:
            views[room] = Observation(room_id=room, state="vacant", observed_at=now)
    data["occupancy"] = list(views.values())
    if event == Event.PROTECT:
        data["workloads"] = [*snapshot.workloads, Workload(
            group_id=GROUP_ID, start=snapshot.start, end=snapshot.end, label="Required patch workload"
        )]
    if event == Event.METER_GAP:
        data.update(meter_valid=False, meter_readings=[])
    if event == Event.WEATHER_GAP:
        data.update(weather_valid=False, weather=[])
    return Snapshot.model_validate(data)


def sources(snapshot: Snapshot) -> list[dict]:
    occupancy = snapshot.occupancy[0] if snapshot.occupancy else None
    age = (snapshot.as_of - occupancy.observed_at).total_seconds() / 60 if occupancy else None
    occupancy_ok = bool(occupancy and occupancy.state != "unknown" and age <= snapshot.max_occupancy_age_minutes)
    return [
        {"kind": "Timetable", "source": "Simulated academic calendar",
         "status": "current", "detail": f"Booking revision {max((b.revision for b in snapshot.bookings), default=0)}"},
        {"kind": "Occupancy", "source": "Simulated aggregate observation",
         "status": "current" if occupancy_ok else "degraded",
         "detail": f"{occupancy.state.capitalize()}, {age:.0f} min old" if occupancy else "Observation missing"},
        {"kind": "Equipment", "source": "Assumed state power and policy",
         "status": "current", "detail": f"{len(snapshot.groups)} groups, essential loads protected"},
        {"kind": "Electricity", "source": "Simulated interval meter",
         "status": "current" if snapshot.meter_valid and snapshot.meter_readings else "degraded",
         "detail": f"{len(snapshot.meter_readings)} 15-minute readings, mapped by group"},
        {"kind": "Weather", "source": "Simulated issue-time forecast",
         "status": "current" if snapshot.weather_valid and snapshot.weather else "degraded",
         "detail": f"{len(snapshot.weather)} observations from forecast vintages"},
    ]

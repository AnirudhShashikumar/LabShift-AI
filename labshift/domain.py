"""Validated, versioned inputs for the energy decision loop."""

from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator


Scenario = Literal["standard", "multi-room", "coordinated-demand"]


class Input(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Group(Input):
    id: str = Field(min_length=1, max_length=60)
    label: str = Field(min_length=1, max_length=100)
    room_id: str
    active_w: int = Field(gt=0, le=100_000)
    standby_w: int = Field(ge=0, le=100_000)
    controllable: bool
    initial_state: Literal["active", "standby"] = "active"
    current_policy_state: Literal["active", "standby"] = "active"
    initial_slots: int = Field(default=4, ge=0, le=96)
    min_active: int = Field(default=1, ge=1, le=96)
    min_standby: int = Field(default=1, ge=1, le=96)
    startup_wmin: int = Field(default=0, ge=0, le=100_000_000)

    @model_validator(mode="after")
    def valid_power(self):
        if self.standby_w > self.active_w:
            raise ValueError("standby power cannot exceed active power")
        return self


class Booking(Input):
    id: str
    room_id: str
    start: AwareDatetime
    end: AwareDatetime
    prep_minutes: int = Field(default=30, ge=0, le=240)
    revision: int = Field(ge=1)
    status: Literal["scheduled", "cancelled"]
    known_at: AwareDatetime | None = None

    @model_validator(mode="after")
    def valid_window(self):
        if self.start >= self.end:
            raise ValueError("booking must have positive duration")
        return self


class Observation(Input):
    room_id: str
    state: Literal["vacant", "occupied", "unknown"]
    observed_at: AwareDatetime
    origin: Literal["simulation", "replay", "clip_inference"] = "simulation"


class Workload(Input):
    group_id: str
    start: AwareDatetime
    end: AwareDatetime
    label: str = Field(min_length=1, max_length=100)

    @model_validator(mode="after")
    def positive_window(self):
        if self.start >= self.end:
            raise ValueError("workload must have positive duration")
        return self


class MeterReading(Input):
    group_id: str
    start: AwareDatetime
    end: AwareDatetime
    wh: float = Field(ge=0, le=100_000)
    known_at: AwareDatetime
    origin: Literal["simulated", "operator reported"] = "simulated"

    @model_validator(mode="after")
    def valid_read(self):
        if not self.start < self.end <= self.known_at:
            raise ValueError("meter reading must cover a complete interval")
        return self


class Weather(Input):
    issued_at: AwareDatetime
    target_at: AwareDatetime
    temperature_c: float = Field(ge=-40, le=60)
    humidity_pct: float = Field(ge=0, le=100)
    origin: Literal["simulated forecast"] = "simulated forecast"

    @model_validator(mode="after")
    def valid_issue(self):
        if self.issued_at > self.target_at:
            raise ValueError("weather issue must precede its target")
        return self


class Snapshot(Input):
    as_of: AwareDatetime
    start: AwareDatetime
    end: AwareDatetime
    step_minutes: Literal[15] = 15
    epoch: int = Field(ge=0)
    groups: tuple[Group, ...] = Field(min_length=1, max_length=10)
    bookings: tuple[Booking, ...] = Field(max_length=60)
    occupancy: tuple[Observation, ...] = Field(max_length=10)
    workloads: tuple[Workload, ...] = Field(default=(), max_length=40)
    meter_valid: bool
    weather_valid: bool
    max_occupancy_age_minutes: int = Field(default=10, ge=1, le=30)
    comparison_groups: tuple[str, ...]
    meter_readings: tuple[MeterReading, ...] = Field(default=(), max_length=960)
    weather: tuple[Weather, ...] = Field(default=(), max_length=96)
    site_id: Literal["teaching-campus-demo"] = "teaching-campus-demo"
    schema_version: Literal[1] = 1
    policy_version: Literal["PS09-demo-v1"] = "PS09-demo-v1"
    max_startups_per_slot: int | None = Field(default=None, ge=1, le=10)
    variant: Scenario = "standard"

    @model_validator(mode="after")
    def scope_and_clock(self):
        seconds = (self.end - self.start).total_seconds()
        if seconds <= 0 or seconds % 900 or seconds > 86_400:
            raise ValueError("horizon must align with 15-minute slots and be no longer than 24 hours")
        if any(t.minute % 15 or t.second or t.microsecond for t in (self.start, self.end)):
            raise ValueError("horizon must begin and end on slot boundaries")
        group_ids = {group.id for group in self.groups}
        rooms = {group.room_id for group in self.groups}
        if len(self.groups) != len(group_ids):
            raise ValueError("equipment group IDs must be unique")
        if not self.comparison_groups or len(set(self.comparison_groups)) != len(self.comparison_groups):
            raise ValueError("comparison groups must be nonempty and unique")
        if not set(self.comparison_groups) <= group_ids:
            raise ValueError("comparison has an unmapped equipment group")
        if any(b.room_id not in rooms or (b.known_at and b.known_at > self.as_of) for b in self.bookings):
            raise ValueError("booking has an unknown room or a future revision")
        if len({b.id for b in self.bookings}) != len(self.bookings):
            raise ValueError("each booking needs one current revision")
        if any(o.room_id not in rooms or o.observed_at > self.as_of for o in self.occupancy):
            raise ValueError("occupancy has an unknown room or a future observation")
        if len({o.room_id for o in self.occupancy}) != len(self.occupancy):
            raise ValueError("each room needs one current occupancy state")
        if any(w.group_id not in group_ids for w in self.workloads):
            raise ValueError("workload has an unknown equipment group")
        if any(m.group_id not in group_ids or m.known_at > self.as_of for m in self.meter_readings):
            raise ValueError("meter reading has an unknown scope or future issue time")
        by_group: dict[str, list[MeterReading]] = {}
        for reading in self.meter_readings:
            by_group.setdefault(reading.group_id, []).append(reading)
        for readings in by_group.values():
            ordered = sorted(readings, key=lambda record: record.start)
            if any(first.end > second.start for first, second in zip(ordered, ordered[1:])):
                raise ValueError("meter intervals must not overlap within a group")
        if any(w.issued_at > self.as_of for w in self.weather):
            raise ValueError("weather forecast has a future issue time")
        return self

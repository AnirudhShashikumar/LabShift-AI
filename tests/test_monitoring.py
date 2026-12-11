from datetime import datetime, timedelta
import json

import pytest

from labshift.monitoring import apply_sample, state_at
from labshift.vision_replay import analyze_clip


START = datetime.fromisoformat("2026-12-12T13:28:00+05:30")


def _sample(prior=None, *, count=0, seconds=0, confidence=0.95, mode="replay"):
    return apply_sample(
        prior,
        count=count,
        at=(START + timedelta(seconds=seconds)).isoformat(),
        confidence=confidence,
        mode=mode,
    )


def _vacant():
    first = _sample()
    second = _sample(first, seconds=1.5)
    return _sample(second, seconds=3)


def test_requires_a_continuous_three_sample_window_to_confirm_empty():
    first = _sample()
    second = _sample(first, seconds=1.5)
    clear = _sample(json.loads(json.dumps(second)), seconds=3)
    assert (first["state"], second["state"], clear["state"]) == (
        "unknown", "unknown", "vacant"
    )
    assert clear["vacant_samples"] == 3
    assert clear["vacant_since"] == first["observed_at"]
    assert clear["observed_at"] == "2026-12-12T07:58:03+00:00"


def test_positive_detection_immediately_restores_the_occupied_guard():
    initial = _vacant()
    occupied = _sample(initial, count=1, seconds=4, confidence=0.10)
    first = _sample(occupied, seconds=5)
    second = _sample(first, seconds=6.5)
    clear = _sample(second, seconds=8)
    assert occupied["state"] == "occupied"
    assert occupied["vacant_samples"] == 0
    assert first["state"] == second["state"] == "occupied"
    assert clear["state"] == "vacant"


def test_new_positive_for_the_same_instant_strengthens_evidence():
    prior = _vacant()
    conflicting = _sample(prior, count=1, seconds=3)
    assert conflicting["accepted"]
    assert conflicting["state"] == "occupied"


def test_duplicates_and_late_samples_do_not_refill_or_clear_a_confirmed_state():
    first = _sample(count=2, seconds=0)
    duplicate = _sample(first, seconds=0)
    earlier = _sample(first, seconds=-1)
    assert duplicate["accepted"] is earlier["accepted"] is False
    assert duplicate["state"] == earlier["state"] == "occupied"
    assert duplicate["observed_at"] == first["observed_at"]
    assert duplicate["count"] == first["count"]


def test_confidence_gaps_and_source_switches_restart_vacancy_evidence():
    first = _sample()
    second = _sample(first, seconds=1.5)
    weak = _sample(second, seconds=3, confidence=0.79999)
    assert weak["state"] == "unknown"
    assert weak["vacant_samples"] == 0
    gap = _sample(second, seconds=6)
    switch = _sample(second, seconds=3, mode="simulation")
    assert gap["state"] == switch["state"] == "unknown"
    assert gap["vacant_samples"] == switch["vacant_samples"] == 1


def test_stale_or_future_sample_is_unknown_without_updating_its_observed_time():
    prior = _vacant()
    assert state_at(prior, at=(START + timedelta(seconds=13)).isoformat())["state"] == "vacant"
    stale = state_at(prior, at=(START + timedelta(seconds=13.1)).isoformat())
    future_sample = state_at(prior, at=START.isoformat())
    assert stale["state"] == future_sample["state"] == "unknown"
    assert stale["observed_at"] == future_sample["observed_at"] == prior["observed_at"]
    assert state_at(None, at=START.isoformat())["state"] == "unknown"


def test_uncalibrated_clip_counts_never_independently_clear_a_room():
    first = _sample(mode="clip_inference", confidence=1)
    second = _sample(first, seconds=1.5, mode="clip_inference", confidence=1)
    third = _sample(second, seconds=3, mode="clip_inference", confidence=1)
    assert third["state"] == "unknown"
    assert third["vacant_samples"] == 0
    assert third["confidence"] == 0.0


@pytest.mark.parametrize(
    "override",
    [
        {"count": -1}, {"count": False}, {"confidence": 1.01},
        {"confidence": float("nan")}, {"mode": "live"},
        {"at": "2026-12-12T13:28:00"},
    ],
)
def test_input_rejects_untrusted_count_quality_source_and_clock(override):
    sample = dict(count=1, at=START.isoformat(), confidence=0.8, mode="simulation")
    sample.update(override)
    with pytest.raises(ValueError):
        apply_sample(None, **sample)


def test_only_aggregate_state_survives_a_prior_record():
    prior = dict(_sample(count=1), raw_frame="not valid state", identity="unsupported field")
    resulting = _sample(prior, count=1, seconds=1.5)
    assert resulting["state"] == "occupied"
    assert "raw_frame" not in resulting
    assert "identity" not in resulting


def test_clip_requires_local_file_format_and_explicit_authorization(tmp_path):
    masquerading = tmp_path / "classroom.mp4"
    masquerading.write_bytes(b"#EXTM3U\nhttps://example.invalid/remote")
    with pytest.raises(ValueError, match="authorization"):
        analyze_clip(masquerading, started_at=START.isoformat(), authorized=False)
    with pytest.raises(ValueError, match="Supported clips"):
        analyze_clip(masquerading, started_at=START.isoformat(), authorized=True)


def test_actual_blank_local_clip_stays_unknown_and_writes_no_frames(tmp_path):
    cv2 = pytest.importorskip("cv2")
    if not hasattr(cv2, "HOGDescriptor_getDefaultPeopleDetector"):
        pytest.skip("OpenCV 4 HOG detector is not installed.")
    np = pytest.importorskip("numpy")
    clip = tmp_path / "no_people.avi"
    writer = cv2.VideoWriter(str(clip), cv2.VideoWriter_fourcc(*"MJPG"), 8, (320, 240))
    assert writer.isOpened()
    try:
        for _ in range(32):
            writer.write(np.zeros((240, 320, 3), dtype=np.uint8))
    finally:
        writer.release()
    run = analyze_clip(clip, started_at=START.isoformat(), authorized=True, max_samples=3)
    assert run["mode"] == "clip_inference"
    assert len(run["samples"]) == 3
    assert all(row["state"] == "unknown" and row["count"] == 0 for row in run["samples"])
    assert sorted(tmp_path.iterdir()) == [clip]
    assert str(clip) not in json.dumps(run)

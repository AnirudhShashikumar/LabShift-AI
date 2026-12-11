"""Aggregate occupancy debounce, adapted from MARTIAN's classroom CCTV policy.

Sampling produces evidence for a schedule review. It never sends device commands.
"""

from __future__ import annotations

from datetime import datetime, timezone
import math


MODES = frozenset({"simulation", "replay", "clip_inference"})
MIN_EMPTY_SAMPLES = 3
MIN_EMPTY_SECONDS = 3.0
MAX_SAMPLE_GAP_SECONDS = 3.0
MIN_EMPTY_CONFIDENCE = 0.80
DEFAULT_FRESHNESS_SECONDS = 10.0


def _timestamp(value: str) -> datetime:
    try:
        instant = datetime.fromisoformat(value)
    except (TypeError, ValueError):
        raise ValueError("Occupancy sample time must be an ISO timestamp with an offset.") from None
    if instant.utcoffset() is None:
        raise ValueError("Occupancy sample time must be an ISO timestamp with an offset.")
    return instant.astimezone(timezone.utc)


def _likelihood(value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError("Occupancy confidence must be a number between 0 and 1.")
    if not math.isfinite(value) or not 0.0 <= value <= 1.0:
        raise ValueError("Occupancy confidence must be a number between 0 and 1.")
    return round(float(value), 4)


def _previous(prior: dict | None) -> dict:
    state = {
        "state": "unknown",
        "observed_at": None,
        "count": None,
        "confidence": None,
        "mode": None,
        "vacant_since": None,
        "vacant_samples": 0,
        "reason": "No occupancy evidence has arrived.",
        "accepted": False,
    }
    if prior is not None:
        state.update({key: prior[key] for key in state.keys() & prior.keys()})
    return state


def apply_sample(
    prior: dict | None, *, count: int, at: str, confidence: float, mode: str
) -> dict:
    """Apply exactly one time-ordered count, returning JSON-serializable state.

    A person detection protects the room immediately. An empty interval needs
    a continuous sequence of distinct, affirmative absence observations.
    Confidence here is the quality of the aggregate observation, not a person
    identity score. The caller supplies one prior result per room/source.
    """
    if type(count) is not int or count < 0:
        raise ValueError("Occupancy count must be a nonnegative integer.")
    if not isinstance(mode, str) or mode not in MODES:
        raise ValueError("Occupancy source must be simulation, replay, or clip_inference.")
    instant = _timestamp(at)
    quality = _likelihood(confidence)
    previous = _previous(prior)
    last_at = _timestamp(previous["observed_at"]) if previous["observed_at"] else None
    strengthens_same_time = instant == last_at and count > 0 and previous["state"] != "occupied"
    if last_at is not None and instant <= last_at and not strengthens_same_time:
        return {**previous, "accepted": False, "reason": "Duplicate or older sample ignored."}

    continuous = (
        last_at is not None
        and previous["mode"] == mode
        and (instant - last_at).total_seconds() <= MAX_SAMPLE_GAP_SECONDS
    )
    preserve_occupancy = continuous and previous["state"] == "occupied"
    result = {
        "state": "unknown",
        "observed_at": instant.isoformat(),
        "count": count,
        "confidence": quality,
        "mode": mode,
        "vacant_since": None,
        "vacant_samples": 0,
        "reason": "Vacancy evidence is insufficient.",
        "accepted": True,
    }
    if count:
        return {**result, "state": "occupied", "reason": "At least one person was detected."}

    if preserve_occupancy:
        result["state"] = "occupied"
    if mode == "clip_inference":
        return {
            **result,
            "confidence": 0.0,
            "reason": "An empty frame from the local detector needs separate vacancy evidence.",
        }
    # Compare the original value so rounding never promotes a weak observation.
    if confidence < MIN_EMPTY_CONFIDENCE:
        return {**result, "reason": "An empty observation lacks sufficient confidence."}

    first_empty = previous["vacant_since"] if continuous else None
    empty_since = _timestamp(first_empty) if first_empty is not None else instant
    samples = previous["vacant_samples"] + 1 if first_empty is not None else 1
    result["vacant_since"] = empty_since.isoformat()
    result["vacant_samples"] = samples
    if samples >= MIN_EMPTY_SAMPLES and (instant - empty_since).total_seconds() >= MIN_EMPTY_SECONDS:
        return {**result, "state": "vacant", "reason": "Consecutive empty observations confirmed vacancy."}
    return {**result, "reason": "Waiting for the vacancy confirmation interval."}


def state_at(
    prior: dict | None, *, at: str, max_age_seconds: float = DEFAULT_FRESHNESS_SECONDS
) -> dict:
    """Project stored evidence at the decision time without renewing its timestamp."""
    if not math.isfinite(max_age_seconds) or max_age_seconds < 0:
        raise ValueError("Occupancy freshness window must be a finite nonnegative duration.")
    instant = _timestamp(at)
    result = _previous(prior)
    if result["observed_at"] is None:
        return result
    age = (instant - _timestamp(result["observed_at"])).total_seconds()
    if age < 0:
        return {**result, "state": "unknown", "reason": "Occupancy sample is newer than the decision time."}
    if age > max_age_seconds:
        return {**result, "state": "unknown", "reason": "Occupancy observation is stale."}
    return result

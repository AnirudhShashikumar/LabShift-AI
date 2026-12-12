"""Current-policy load forecasts, trained on an explicitly simulated teaching lab."""

from __future__ import annotations

from datetime import datetime, timedelta
from functools import lru_cache
from hashlib import blake2s, sha256
import json
import os
from pathlib import Path
import tempfile
from threading import Lock
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd


SITE_ZONE = ZoneInfo("Asia/Kolkata")
STEP_MINUTES = 15
HORIZON = 96
SIMULATION_VERSION = "campus-15min-v1"
MODEL_VERSION = "day-ahead-v2"
SOURCE = "Simulated campus meter and issued weather"
ARTIFACT_LOCK = Lock()
REFERENCE_ACTIVE_KW = 2.4
REFERENCE_STANDBY_KW = 0.4
REFERENCE_ESSENTIAL_KW = 0.34


def temporal_features(
    values, calendar, origins, horizon, *, periods_per_day, delay=0, ambient=None
):
    """Build direct-horizon rows with only readings known before each issue.

    The issue index is the first unfinished interval. All measurements are
    interval-start labeled, so indices strictly below issue have completed.
    The target can start one interval later when issuing off the slot grid.
    """
    origins = np.asarray(origins, dtype=int)
    issue = np.repeat(origins, horizon)
    lead = np.tile(np.arange(horizon) + delay, len(origins))
    target = issue + lead
    week = 7 * periods_per_day
    lag_day_index = target - periods_per_day
    lag_day = np.where(
        lag_day_index < issue,
        values[lag_day_index.clip(min=0)],
        values[lag_day_index - periods_per_day],
    )
    lag_week = values[target - week]
    prior_weeks = np.stack([values[target - k * week] for k in range(1, 5)])
    seasonal_median = np.median(prior_weeks, axis=0)
    rolling = np.cumsum(np.r_[0.0, values])
    daily_trailing = (rolling[issue] - rolling[issue - periods_per_day]) / periods_per_day
    target_time = calendar[target]
    hours = np.asarray(target_time.hour) + np.asarray(target_time.minute) / 60.0
    weekdays = np.asarray(target_time.day_of_week)
    features = [
        lead / periods_per_day,
        np.sin(2 * np.pi * hours / 24),
        np.cos(2 * np.pi * hours / 24),
        np.sin(2 * np.pi * weekdays / 7),
        np.cos(2 * np.pi * weekdays / 7),
        (weekdays < 5).astype(float),
        values[issue - 1],
        lag_day,
        lag_week,
        daily_trailing,
        seasonal_median,
    ]
    if ambient is not None:
        # Prospective weather vintage: season/diurnal curve plus the
        # last observed temperature anomaly, decayed from the issue time.
        expected = _weather_curve(calendar)
        anomaly_at_issue = ambient[issue - 1] - expected[issue - 1]
        forecast_temp = expected[target] + anomaly_at_issue * np.exp(
            -lead / periods_per_day
        )
        features.extend([forecast_temp, _open_lab(target_time).astype(float)])
    baselines = {
        "Previous day": lag_day,
        "Seasonal naive": lag_week,
        "Seasonal median": seasonal_median,
    }
    return np.column_stack(features), target, baselines


def load_lightgbm():
    """Degrade gracefully when a deployment lacks the optional OpenMP library."""
    try:
        import lightgbm as lgb
    except (ImportError, OSError):
        return None
    return lgb


def fit_lightgbm(lgb, features, targets):
    model = lgb.LGBMRegressor(
        n_estimators=145,
        learning_rate=0.06,
        num_leaves=19,
        min_child_samples=12,
        random_state=41,
        n_jobs=1,
        verbosity=-1,
        deterministic=True,
        force_col_wise=True,
    )
    model.fit(features, targets)
    return model.booster_


def error_metrics(actual, forecast_values):
    error = np.asarray(forecast_values) - np.asarray(actual)
    denominator = float(np.abs(actual).sum())
    return {
        "mae_kwh": round(float(np.abs(error).mean()), 6),
        "rmse_kwh": round(float(np.sqrt(np.square(error).mean())), 6),
        "wape_percent": round(100 * float(np.abs(error).sum()) / denominator, 4)
        if denominator
        else None,
    }


def _weather_curve(index):
    hours = np.asarray(index.hour) + np.asarray(index.minute) / 60
    yearly = np.asarray(index.day_of_year)
    return 24 + 4 * np.cos(2 * np.pi * (hours - 15) / 24) + 1.7 * np.sin(
        2 * np.pi * (yearly - 70) / 365.25
    )


def _open_lab(index):
    hours = np.asarray(index.hour) + np.asarray(index.minute) / 60
    weekdays = np.asarray(index.day_of_week) < 5
    return weekdays & (((hours >= 8.5) & (hours < 12.75)) | ((hours >= 13.5) & (hours < 17)))


def _noise(index, seed):
    """Time-keyed deterministic noise so overlapping history queries agree."""
    slots = (index.as_unit("ns").asi8 // pd.Timedelta(minutes=15).value)
    mixed = np.asarray(slots, dtype=np.uint64) + np.uint64(seed)
    mixed ^= mixed >> np.uint64(16)
    mixed *= np.uint64(0x45D9F3B)
    mixed ^= mixed >> np.uint64(16)
    return ((mixed & np.uint64(65535)).astype(float) / 32767.5) - 1.0


def simulated_meter(index, room_id):
    """Compute kWh from workstation states, fixed service, weather and noise."""
    seed = int.from_bytes(blake2s(room_id.encode(), digest_size=4).digest(), "big")
    day_noise = _noise(index.normalize(), seed)
    ambient = _weather_curve(index) + 1.8 * day_noise + 0.3 * _noise(index, seed + 53)
    scheduled = _open_lab(index)
    workstation_kw = np.where(scheduled, REFERENCE_ACTIVE_KW, REFERENCE_STANDBY_KW)
    cooling_kw = np.maximum(ambient - 23, 0) * np.where(scheduled, 0.10, 0.035)
    misc_kw = 0.06 * _noise(index, seed + 17) + np.where(scheduled, 0.16, 0.035)
    total_kw = workstation_kw + REFERENCE_ESSENTIAL_KW + cooling_kw + misc_kw
    return total_kw * (STEP_MINUTES / 60), ambient


def _atomic_write(path, contents):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temporary = Path(handle.name)
        try:
            handle.write(contents)
            handle.close()
            os.chmod(temporary, 0o600)
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def _artifact_dir():
    configured = os.environ.get("LABSHIFT_MODEL_DIR")
    return Path(configured) if configured else Path(tempfile.gettempdir()) / "labshift-models"


def _seasonal_options(baselines):
    weekly_mean = (baselines["Seasonal naive"] + baselines["Seasonal median"]) / 2
    return {**baselines, "Weekly–median mean": weekly_mean}


@lru_cache(maxsize=8)
def _trained_for(day, room_id, artifact_dir):
    cutoff = pd.Timestamp(day, tz=SITE_ZONE)
    start = cutoff - pd.Timedelta(days=84)
    grid = pd.date_range(start, cutoff, freq="15min", inclusive="left")
    values, ambient = simulated_meter(grid, room_id)
    # Selection and calibration use non-overlapping noon issues, closer to
    # the afternoon teaching-lab replay than the external midnight study.
    validation_start = len(grid) - 21 * HORIZON + HORIZON // 2
    calibration_start = validation_start + 14 * HORIZON
    train_origins = np.arange(4 * 7 * HORIZON, validation_start - 2 * HORIZON + 1, HORIZON)
    validation_origins = np.arange(validation_start, calibration_start, HORIZON)
    calibration_origins = np.arange(calibration_start, len(grid) - HORIZON + 1, HORIZON)
    x_val, val_target, val_baseline = temporal_features(
        values, grid, validation_origins, HORIZON, periods_per_day=HORIZON, ambient=ambient
    )
    x_calibration, calibration_target, calibration_baseline = temporal_features(
        values, grid, calibration_origins, HORIZON, periods_per_day=HORIZON, ambient=ambient
    )
    val_predictions = _seasonal_options(val_baseline)
    calibration_predictions = _seasonal_options(calibration_baseline)
    lgb = load_lightgbm()
    model = None
    artifact_id = sha256(f"{SIMULATION_VERSION}:{MODEL_VERSION}:{day}:{room_id}".encode()).hexdigest()[:20]
    cache_file = Path(artifact_dir) / f"{artifact_id}.txt"
    persistence = "Seasonal fallback"
    if lgb is not None:
        try:
            metadata_file = cache_file.with_suffix(".json")
            if cache_file.is_file() and metadata_file.is_file():
                metadata = json.loads(metadata_file.read_text())
                model_bytes = cache_file.read_bytes()
                if (
                    isinstance(metadata, dict)
                    and metadata.get("model_sha256") == sha256(model_bytes).hexdigest()
                    and metadata.get("lightgbm_version") == lgb.__version__
                    and metadata.get("simulation") == SIMULATION_VERSION
                    and metadata.get("model_version") == MODEL_VERSION
                ):
                    model = lgb.Booster(model_str=model_bytes.decode())
            if model is not None:
                persistence = "Loaded versioned LightGBM artifact"
        except (lgb.basic.LightGBMError, OSError, UnicodeError, ValueError):
            model = None
        if model is None:
            x_train, train_target, _ = temporal_features(
                values, grid, train_origins, HORIZON, periods_per_day=HORIZON, ambient=ambient
            )
            model = fit_lightgbm(lgb, x_train, values[train_target])
            persistence = "In-memory LightGBM"
            try:
                cache_file.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
                model_bytes = model.model_to_string().encode()
                _atomic_write(cache_file, model_bytes)
                metadata = {
                    "simulation": SIMULATION_VERSION,
                    "model_version": MODEL_VERSION,
                    "room": room_id,
                    "training_first_issue": grid[train_origins[0]].isoformat(),
                    "training_last_target": grid[train_target[-1]].isoformat(),
                    "validation_first_issue": grid[validation_origins[0]].isoformat(),
                    "validation_last_target": grid[val_target[-1]].isoformat(),
                    "forecast_grain_minutes": STEP_MINUTES,
                    "model_sha256": sha256(model_bytes).hexdigest(),
                    "lightgbm_version": lgb.__version__,
                }
                _atomic_write(cache_file.with_suffix(".json"), json.dumps(metadata, indent=2).encode())
                persistence = "Persisted versioned LightGBM artifact"
            except OSError:
                pass
        val_predictions["LightGBM"] = model.predict(x_val, num_threads=1).clip(min=0)
        calibration_predictions["LightGBM"] = model.predict(x_calibration, num_threads=1).clip(min=0)

    comparison = {name: error_metrics(values[val_target], pred) for name, pred in val_predictions.items()}
    serving = min(comparison, key=lambda model_name: comparison[model_name]["mae_kwh"])
    calibration = {}
    for name, prediction in calibration_predictions.items():
        residual = values[calibration_target] - prediction
        p10, p90 = np.quantile(residual, [0.10, 0.90])
        lower, upper = min(0.0, float(p10)), max(0.0, float(p90))
        coverage = np.mean((residual >= lower) & (residual <= upper))
        calibration[name] = {"lower": lower, "upper": upper, "coverage": round(float(coverage) * 100, 1)}
    validation = {
        "type": "Chronological validation on simulated meter",
        "start": grid[validation_origins[0]].isoformat(),
        "end": grid[calibration_start].isoformat(),
        "origins": len(validation_origins),
        "samples": len(val_target),
        "models": comparison,
    }
    calibration_window = {"start": grid[calibration_start].isoformat(),
                          "end": (grid[calibration_target[-1]] + pd.Timedelta(minutes=STEP_MINUTES)).isoformat(),
                          "samples": len(calibration_target), "methods": calibration}
    return model, serving, artifact_id, persistence, calibration_window, validation


def forecast(as_of, *, room_id="lab-a", weather_available=True, weather_vintages=()):
    """Return a current-policy forecast and historical simulated meter trace."""
    issue = pd.Timestamp(as_of)
    if issue.tzinfo is None:
        raise ValueError("Forecast issue time needs an explicit UTC offset.")
    issue = issue.tz_convert(SITE_ZONE)
    target_start = issue.ceil("15min")
    cutoff = issue.floor("15min")
    delay = int(cutoff != target_start)
    day = issue.date().isoformat()
    with ARTIFACT_LOCK:
        model, serving, artifact_id, persistence, calibration, validation = _trained_for(
            day, room_id, str(_artifact_dir())
        )
    fallback_reason = None
    if not weather_available:
        seasonal = (name for name in validation["models"] if name != "LightGBM")
        serving = min(seasonal, key=lambda name: validation["models"][name]["mae_kwh"])
        fallback_reason = "Weather observation unavailable. Using a scored seasonal forecast."
        persistence = "Seasonal fallback"
    elif model is None:
        fallback_reason = "LightGBM runtime unavailable. Using a scored seasonal forecast."
    elif serving != "LightGBM":
        fallback_reason = "A seasonal method performed best on chronological validation."

    # Generate only completely observed history. Future meter values are
    # explicitly missing and cannot silently become features.
    history_grid = pd.date_range(cutoff - pd.Timedelta(days=35), cutoff, freq="15min", inclusive="left")
    values, ambient = simulated_meter(history_grid, room_id)
    future_grid = pd.date_range(cutoff, periods=HORIZON + delay, freq="15min")
    calendar = history_grid.append(future_grid)
    x, targets, baseline = temporal_features(
        np.r_[values, np.full(len(future_grid), np.nan)],
        calendar,
        [len(values)],
        HORIZON,
        periods_per_day=HORIZON,
        delay=delay,
        ambient=np.r_[ambient, np.full(len(future_grid), np.nan)] if weather_available else None,
    )
    supplied_weather = {}
    for record in sorted(weather_vintages, key=lambda item: item.issued_at):
        if weather_available and record.issued_at <= issue:
            supplied_weather[pd.Timestamp(record.target_at).tz_convert(SITE_ZONE)] = record.temperature_c
    weather_overrides = 0
    for index, target in enumerate(targets):
        when = calendar[target]
        if when in supplied_weather:
            x[index, -2] = supplied_weather[when]
            weather_overrides += 1
    learned = model.predict(x, num_threads=1).clip(min=0) if model is not None and weather_available else None
    estimate = learned if serving == "LightGBM" else _seasonal_options(baseline)[serving]
    uncertainty = calibration["methods"][serving]
    reference_kw = (
        np.where(_open_lab(calendar[targets]), REFERENCE_ACTIVE_KW, REFERENCE_STANDBY_KW)
        + REFERENCE_ESSENTIAL_KW
    )
    points = []
    for idx, (target, quantity) in enumerate(zip(targets, estimate, strict=True)):
        points.append({
            "time": calendar[target].isoformat(),
            "kwh": round(float(quantity), 5),
            "baseline_kwh": round(float(baseline["Seasonal naive"][idx]), 5),
            "lightgbm_kwh": round(float(learned[idx]), 5) if learned is not None else None,
            "reference_equipment_kwh": round(float(reference_kw[idx]) * STEP_MINUTES / 60, 6),
            "lower_kwh": round(max(0.0, float(quantity) + uncertainty["lower"]), 5),
            "upper_kwh": round(float(quantity) + uncertainty["upper"], 5),
        })
    return {
        "model": serving,
        "source": SOURCE if serving == "LightGBM" else "Simulated campus meter",
        "origin": issue.isoformat(),
        "step_minutes": STEP_MINUTES,
        "points": points,
        "history": [
            {"time": time.isoformat(), "kwh": round(float(energy), 5)}
            for time, energy in zip(history_grid[-HORIZON:], values[-HORIZON:], strict=True)
        ],
        "artifact_id": artifact_id,
        "artifact_status": persistence,
        "fallback_reason": fallback_reason,
        "interval_method": "Later simulated calibration residual quantiles, widened to include the point",
        "selection": {
            "rule": "Lowest MAE among eligible candidates on this room’s simulated validation window.",
            "rationale": fallback_reason or "LightGBM had the lowest MAE on this room’s simulated validation window.",
            "scored_mae_kwh": validation["models"][serving]["mae_kwh"],
            "horizon_hours": HORIZON * STEP_MINUTES // 60,
        },
        "reliability": {
            "method": "Central residual quantiles from a later simulated calibration period. Coverage describes that period.",
            "calibration_start": calibration["start"],
            "calibration_end": calibration["end"],
            "calibration_samples": calibration["samples"],
            "calibration_coverage_percent": uncertainty["coverage"],
        },
        "baseline_model": "Seasonal naive",
        "validation": validation,
        "weather_vintage": {
            "issued_at": issue.isoformat(),
            "observed_through": cutoff.isoformat(),
            "method": "Simulated diurnal temperature curve corrected from last known anomaly",
            "supplied_values_used": weather_overrides,
            "used_in_selected_model": serving == "LightGBM",
        } if weather_available else None,
    }

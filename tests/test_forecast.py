from datetime import datetime, timedelta
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from labshift import forecast, forecast_bench, forecast_review


SEASONAL_MODELS = {"Previous day", "Seasonal median", "Seasonal naive", "Weekly–median mean"}


def test_direct_horizon_excludes_issue_and_future_targets():
    grid = pd.date_range("2026-09-01", periods=96 * 35, freq="15min")
    actual = np.arange(len(grid), dtype=float) + 1
    issue = 96 * 33
    altered = actual.copy()
    altered[issue:] = np.nan
    first, targets, baseline = forecast.temporal_features(
        actual, grid, [issue], 96, periods_per_day=96, delay=1
    )
    second, after, repeat = forecast.temporal_features(
        altered, grid, [issue], 96, periods_per_day=96, delay=1
    )
    np.testing.assert_array_equal(targets, after)
    np.testing.assert_allclose(first, second)
    for name in baseline:
        np.testing.assert_allclose(baseline[name], repeat[name])
    assert targets[0] == issue + 1 and targets[-1] == issue + 96
    assert baseline["Previous day"][-1] == actual[issue - 96]


def test_history_and_issued_weather_grid_are_deterministic():
    grid = pd.date_range("2026-12-10", periods=192, freq="15min", tz=forecast.SITE_ZONE)
    energy, ambient = forecast.simulated_meter(grid, "lab-a")
    assert (energy > 0).all()
    overlapping_energy, overlapping_weather = forecast.simulated_meter(grid[50:110], "lab-a")
    np.testing.assert_array_equal(energy[50:110], overlapping_energy)
    np.testing.assert_array_equal(ambient[50:110], overlapping_weather)


def test_forecast_trains_on_past_and_outputs_96_current_policy_intervals(tmp_path, monkeypatch):
    monkeypatch.setenv("LABSHIFT_MODEL_DIR", str(tmp_path))
    issue = datetime.fromisoformat("2026-12-11T13:25:00+05:30")
    result = forecast.forecast(issue)
    assert result["origin"] == issue.isoformat()
    assert result["step_minutes"] == 15
    assert result["source"].startswith("Simulated")
    assert len(result["history"]) == len(result["points"]) == 96
    assert result["points"][0]["time"] == "2026-12-11T13:30:00+05:30"
    assert datetime.fromisoformat(result["history"][-1]["time"]) + timedelta(minutes=15) <= issue
    assert datetime.fromisoformat(result["validation"]["end"]) < issue
    reliability = result["reliability"]
    assert result["validation"]["end"] <= reliability["calibration_start"]
    assert datetime.fromisoformat(reliability["calibration_end"]) <= issue
    assert reliability["calibration_samples"] == 6 * 96
    assert 79 <= reliability["calibration_coverage_percent"] <= 100
    assert result["selection"]["horizon_hours"] == 24
    assert result["selection"]["scored_mae_kwh"] == min(
        score["mae_kwh"] for score in result["validation"]["models"].values()
    )
    for point in result["points"]:
        assert 0 <= point["lower_kwh"] <= point["kwh"] <= point["upper_kwh"]
    if forecast.load_lightgbm() is not None:
        assert "LightGBM" in result["validation"]["models"]
        assert len(list(tmp_path.glob("*.txt"))) == 1
        assert len(list(tmp_path.glob("*.json"))) == 1
        forecast._trained_for.cache_clear()
        repeated = forecast.forecast(issue)
        assert repeated["artifact_status"] == "Loaded versioned LightGBM artifact"
        assert repeated["points"] == result["points"]


def test_runtime_fallback_uses_a_scored_seasonal_method(tmp_path, monkeypatch):
    monkeypatch.setenv("LABSHIFT_MODEL_DIR", str(tmp_path))
    monkeypatch.setattr(forecast, "load_lightgbm", lambda: None)
    result = forecast.forecast("2026-12-11T13:25:00+05:30")
    assert result["model"] in SEASONAL_MODELS
    assert result["artifact_status"] == "Seasonal fallback"
    assert len(result["points"]) == 96
    assert "LightGBM" not in result["validation"]["models"]


def test_weather_loss_selects_a_seasonal_forecast_with_disclosed_provenance(tmp_path, monkeypatch):
    monkeypatch.setenv("LABSHIFT_MODEL_DIR", str(tmp_path))
    result = forecast.forecast("2026-12-11T13:25:00+05:30", weather_available=False)
    assert result["model"] in SEASONAL_MODELS
    assert result["source"] == "Simulated campus meter"
    assert result["weather_vintage"] is None
    assert "Weather observation unavailable" in result["fallback_reason"]
    assert all(point["kwh"] > 0 for point in result["points"])


def test_benchmark_uses_time_ordered_nonoverlapping_full_horizons():
    grid = pd.date_range("2016-01-01", "2017-01-01", freq="h", inclusive="left")
    expected = {"train": 56, "validation": 14, "test": 14}
    spans = []
    for split, (start, end) in forecast_bench.WINDOWS.items():
        issues = forecast_bench.issue_indices(grid, start, end)
        assert len(issues) == expected[split]
        assert grid[issues[0]] == pd.Timestamp(start)
        assert grid[issues[-1]] + pd.Timedelta(hours=24) == pd.Timestamp(end)
        spans.append((issues[0], issues[-1] + 23))
    assert spans[1][0] - spans[0][1] > 24
    assert spans[2][0] - spans[1][1] > 24


def test_benchmark_artifact_identifies_separate_observed_held_out_lane():
    path = Path(__file__).parents[1] / "evidence" / "forecast_benchmark.json"
    evidence = json.loads(path.read_text())
    assert evidence["source_sha256"] == forecast_bench.SOURCE_SHA256
    assert evidence["native_step_minutes"] == 60
    assert evidence["values_per_model_per_meter_test"] == 336
    assert set(evidence["by_meter"]) == set(forecast_bench.METERS)
    assert "Cleaned observed public" in evidence["source_type"]
    assert set(evidence["pooled"]["test"]) >= {"Seasonal naive", "LightGBM", "Ridge"}


def test_forecast_review_uses_validation_selection_and_a_new_holdout():
    path = Path(__file__).parents[1] / "evidence" / "forecast_review.json"
    evidence = json.loads(path.read_text())
    windows = evidence["windows"]
    assert windows["train"]["end_exclusive"] < windows["validation"]["start"]
    assert windows["validation"]["end_exclusive"] < windows["holdout"]["start"]
    assert forecast_bench.WINDOWS["test"][1] < windows["holdout"]["start"]
    assert evidence["holdout_samples_per_model"] == (
        windows["holdout"]["origins_per_meter"] * len(forecast_bench.METERS) * forecast_bench.HORIZON
    )
    assert evidence["source_sha256"] == forecast_bench.SOURCE_SHA256
    for meter in evidence["by_meter"].values():
        named = meter["selected_on_validation"]
        assert meter["validation"][named]["mae_kwh"] == min(
            score["mae_kwh"] for score in meter["validation"].values()
        )
        assert meter["holdout"][forecast_review.SELECTED] == meter["holdout"][named]


def test_rejects_unzoned_forecast_instead_of_assuming_local_time():
    with pytest.raises(ValueError, match="explicit UTC offset"):
        forecast.forecast("2026-12-11T13:25:00")

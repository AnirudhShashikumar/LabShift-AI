"""Evaluate prespecified forecast alternatives on a new frozen DOE holdout."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from .forecast import error_metrics, fit_lightgbm, load_lightgbm, temporal_features
from .forecast_bench import HORIZON, METERS, SOURCE_SHA256, SOURCE_URL, issue_indices, load_series


# New target period set before executing this experiment. It follows the
# historical August test used by forecast_bench.py and remains out of fitting.
WINDOWS = {
    "train": ("2016-05-02", "2016-07-18"),
    "validation": ("2016-07-19", "2016-08-16"),
    "holdout": ("2016-09-01", "2016-10-27"),
}
BENCHMARK = "DOE BuildingsBench v2.0.0, BDG-2 Bear 2016"
SEASONAL = "Seasonal naive"
SELECTED = "Validation-selected per meter"
HORIZON_BANDS = (
    ("Hours 1–6", slice(0, 6)), ("Hours 7–12", slice(6, 12)),
    ("Hours 13–18", slice(12, 18)), ("Hours 19–24", slice(18, 24)),
)


def predict(values, calendar, indices, direct, residual):
    features, targets, baselines = temporal_features(
        values, calendar, indices, HORIZON, periods_per_day=HORIZON
    )
    weekly = baselines[SEASONAL]
    prediction = {**baselines, "Weekly–median mean": (weekly + baselines["Seasonal median"]) / 2}
    prediction["Direct LightGBM"] = direct.predict(features, num_threads=1).clip(min=0)
    corrected = (weekly + residual.predict(features, num_threads=1)).clip(min=0)
    prediction["Residual LightGBM"] = corrected
    prediction["Weekly–residual mean"] = (weekly + corrected) / 2
    return values[targets], prediction, calendar[targets]


def by_horizon(actual, predictions):
    actual_by_origin = actual.reshape(-1, HORIZON)
    predictions_by_origin = predictions.reshape(-1, HORIZON)
    return {
        label: error_metrics(actual_by_origin[:, band].ravel(), predictions_by_origin[:, band].ravel())
        for label, band in HORIZON_BANDS
    }


def _review_meter(values, calendar, issues, lgb):
    training_features, target_ids, baseline = temporal_features(
        values, calendar, issues["train"], HORIZON, periods_per_day=HORIZON
    )
    targets = values[target_ids]
    direct = fit_lightgbm(lgb, training_features, targets)
    residual = fit_lightgbm(lgb, training_features, targets - baseline[SEASONAL])
    actual_val, val, _ = predict(values, calendar, issues["validation"], direct, residual)
    validation = {name: error_metrics(actual_val, forecast) for name, forecast in val.items()}
    # Stable iteration order keeps the simpler method when scores are identical.
    chosen = min(validation, key=lambda name: validation[name]["mae_kwh"])
    return validation, chosen, predict(values, calendar, issues["holdout"], direct, residual)


def run_review(csv_path):
    lgb = load_lightgbm()
    if lgb is None:
        raise RuntimeError("The forecast review needs LightGBM and its OpenMP runtime.")
    calendar, frame = load_series(Path(csv_path))
    issues = {split: issue_indices(calendar, *window) for split, window in WINDOWS.items()}
    by_meter = {}
    holdout_targets = []
    holdout_predictions = {}
    for meter in METERS:
        series = frame[meter].to_numpy(dtype=float)
        validation, chosen, (actual, predictions, target_times) = _review_meter(
            series, calendar, issues, lgb
        )
        predictions[SELECTED] = predictions[chosen]
        weekdays = np.asarray(target_times.day_of_week) < 5
        by_meter[meter] = {
            "selected_on_validation": chosen,
            "validation": validation,
            "holdout": {name: error_metrics(actual, estimate) for name, estimate in predictions.items()},
            "weekday_weekly_baseline_mae_kwh": error_metrics(
                actual[weekdays], predictions[SEASONAL][weekdays]
            )["mae_kwh"],
            "weekend_weekly_baseline_mae_kwh": error_metrics(
                actual[~weekdays], predictions[SEASONAL][~weekdays]
            )["mae_kwh"],
        }
        holdout_targets.append(actual)
        for name, estimate in predictions.items():
            holdout_predictions.setdefault(name, []).append(estimate)

    actual = np.concatenate(holdout_targets)
    pooled = {name: np.concatenate(predictions) for name, predictions in holdout_predictions.items()}
    return {
        "status": "executed",
        "dataset": BENCHMARK,
        "source_type": "Cleaned observed public education-building meters",
        "source_url": SOURCE_URL,
        "source_sha256": SOURCE_SHA256,
        "meters": list(METERS),
        "native_step_minutes": 60,
        "horizon_hours": HORIZON,
        "windows": {
            split: {"start": start, "end_exclusive": end, "origins_per_meter": len(issues[split])}
            for split, (start, end) in WINDOWS.items()
        },
        "protocol": (
            "Issue at source-grid midnight using completed hourly intervals. "
            "Use the frozen historical LightGBM settings for both raw load and residual targets. "
            "Fit per meter with no holdout target fitting, feature selection or tuning. "
            "The two equal-weight ensembles are fixed before evaluation. "
            "Select once per meter on validation MAE and score all candidates on the new holdout. "
            "Earlier completed holdout readings may enter later lag features as in live operation."
        ),
        "scope": (
            "A later period on the same three public meters. The original August artifact is unchanged. "
            "No weather, occupancy or campus calendar features are available on this lane."
        ),
        "versions": {"lightgbm": lgb.__version__, "numpy": np.__version__, "pandas": pd.__version__},
        "holdout_samples_per_model": len(actual),
        "pooled": {"holdout": {name: error_metrics(actual, estimate) for name, estimate in pooled.items()}},
        "holdout_by_horizon": {name: by_horizon(actual, estimate) for name, estimate in pooled.items()},
        "by_meter": by_meter,
        "reproduce": (
            "./run_labshift.sh -m labshift.forecast_review --csv /path/to/Bear_clean_2016.csv "
            "--output evidence/forecast_review.json"
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = json.dumps(run_review(args.csv), indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.write_text(result, encoding="utf-8")
    else:
        print(result, end="")


if __name__ == "__main__":
    main()

"""Reproduce the independent DOE public-meter day-ahead forecast benchmark."""

from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .forecast import error_metrics, fit_lightgbm, load_lightgbm, temporal_features


SOURCE_URL = (
    "https://oedi-data-lake.s3.us-west-2.amazonaws.com/buildings-bench/"
    "v2.0.0/BuildingsBench/BDG-2/Bear_clean%3D2016.csv"
)
SOURCE_SHA256 = "b67d16a8ccdccc13aabf8228dd2b1b96b8fdbda75c2933646f68de12c04c160a"
METERS = ("Bear_education_Lidia", "Bear_education_Lewis", "Bear_education_Darrell")
WINDOWS = {
    "train": ("2016-06-06", "2016-08-01"),
    "validation": ("2016-08-02", "2016-08-16"),
    "test": ("2016-08-17", "2016-08-31"),
}
HORIZON = 24


def load_series(path: Path):
    with path.open("rb") as handle:
        checksum = sha256(handle.read()).hexdigest()
    if checksum != SOURCE_SHA256:
        raise ValueError("File hash does not match the frozen DOE Bear 2016 source.")
    frame = pd.read_csv(path, usecols=["timestamp", *METERS], parse_dates=["timestamp"])
    calendar = pd.DatetimeIndex(frame["timestamp"])
    if len(frame) != 8784 or not calendar.is_unique or not calendar.is_monotonic_increasing:
        raise ValueError("Expected all 8,784 unique observations of the Bear 2016 series.")
    if not (np.diff(calendar.as_unit("ns").asi8) == pd.Timedelta(hours=1).value).all():
        raise ValueError("The frozen meter grid needs one reading per source-native hour.")
    if not np.isfinite(frame[list(METERS)].to_numpy()).all():
        raise ValueError("Missing or non-finite meter interval.")
    if (frame[list(METERS)] <= 0).any().any():
        raise ValueError("A selected frozen meter has a nonpositive interval.")
    return calendar, frame


def issue_indices(calendar, start, end):
    first, stop = pd.Timestamp(start), pd.Timestamp(end)
    # Each rolling origin uses only the observations complete at its issue.
    # Reject truncated target windows at the half-open split boundaries.
    origin_mask = (
        (calendar.hour == 0)
        & (calendar >= first)
        & (calendar + pd.Timedelta(hours=HORIZON) <= stop)
    )
    return np.flatnonzero(origin_mask)


def run_benchmark(csv_path):
    import sklearn

    calendar, frame = load_series(Path(csv_path))
    issues = {split: issue_indices(calendar, *window) for split, window in WINDOWS.items()}
    results = {}
    pooled = {}
    lgb = load_lightgbm()

    for meter in METERS:
        values = frame[meter].to_numpy(dtype=float)
        features, targets, _ = temporal_features(
            values, calendar, issues["train"], HORIZON, periods_per_day=HORIZON
        )
        ridge = make_pipeline(StandardScaler(), Ridge(alpha=7.0))
        ridge.fit(features, values[targets])
        model = fit_lightgbm(lgb, features, values[targets]) if lgb is not None else None
        meter_results = {}

        for split in ("validation", "test"):
            x_eval, eval_target, forecasts = temporal_features(
                values, calendar, issues[split], HORIZON, periods_per_day=HORIZON
            )
            actual = values[eval_target]
            forecasts["Ridge"] = ridge.predict(x_eval).clip(min=0)
            if model is not None:
                forecasts["LightGBM"] = model.predict(x_eval, num_threads=1).clip(min=0)
            meter_results[split] = {name: error_metrics(actual, pred) for name, pred in forecasts.items()}
            for name, prediction in forecasts.items():
                item = pooled.setdefault(split, {}).setdefault(name, ([], []))
                item[0].append(actual)
                item[1].append(prediction)

        best_reference = min(
            (name for name in meter_results["validation"] if name != "LightGBM"),
            key=lambda name: meter_results["validation"][name]["mae_kwh"],
        )
        meter_results["reference_selected_on_validation"] = best_reference
        if model is not None:
            test = meter_results["test"]
            meter_results["test_mae_improvement_vs_selected_reference_percent"] = round(
                (1 - test["LightGBM"]["mae_kwh"] / test[best_reference]["mae_kwh"]) * 100, 3
            )
        results[meter] = meter_results

    aggregate = {
        split: {
            name: error_metrics(np.concatenate(actual), np.concatenate(forecasts))
            for name, (actual, forecasts) in models.items()
        }
        for split, models in pooled.items()
    }
    return {
        "dataset": "DOE BuildingsBench v2.0.0, BDG-2 Bear 2016",
        "source_type": "Cleaned observed public education-building meters",
        "source_url": SOURCE_URL,
        "source_sha256": SOURCE_SHA256,
        "attribution": "Building Data Genome 2 authors and DOE BuildingsBench",
        "upstream_license": "CC BY-SA 4.0",
        "native_step_minutes": 60,
        "target_unit": "kWh per interval",
        "timezone": "Source-native timestamp grid, no inferred local or UTC mapping",
        "held_out_scope": "Public forecasting only. Campus policy evaluation is separate.",
        "meters": list(METERS),
        "chronological_target_windows": {
            split: {"start": start, "end_exclusive": end, "origins_per_meter": len(issues[split])}
            for split, (start, end) in WINDOWS.items()
        },
        "features": "Direct 24-step horizon, target calendar, prior-day and weekly history, trailing day mean, last completed reading, and prior-weeks median",
        "as_of_policy": "Issue at source-grid midnight. Use only completed earlier intervals. No public weather or campus timetable.",
        "versions": {
            "pandas": pd.__version__,
            "numpy": np.__version__,
            "scikit_learn": sklearn.__version__,
            "lightgbm": lgb.__version__ if lgb else None,
        },
        "metrics": {
            "mae_kwh": "Mean absolute error across hourly targets",
            "rmse_kwh": "Root mean squared error across hourly targets",
            "wape_percent": "100 times sum absolute error divided by sum observed magnitude",
        },
        "values_per_model_per_meter_test": len(issues["test"]) * HORIZON,
        "pooled": aggregate,
        "by_meter": results,
        "reproduce": "python -m labshift.forecast_bench --csv /path/to/Bear_clean_2016.csv --output evidence/forecast_benchmark.json",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = json.dumps(run_benchmark(args.csv), indent=2, ensure_ascii=False) + "\n"
    if args.output is not None:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(result)
    else:
        print(result, end="")


if __name__ == "__main__":
    main()

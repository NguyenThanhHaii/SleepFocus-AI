"""Utility functions for SleepFocus-AI backend."""

from __future__ import annotations

import math
import uuid
from datetime import datetime, timezone
from typing import Any

import numpy as np

REQUIRED_INPUT_FIELDS = ["sleep_duration_hrs", "exercise_day", "stress_score"]

EXCLUDED_DEPLOYMENT_FEATURES = [
    "sleep_quality_score",
    "rem_percentage",
    "deep_sleep_percentage",
]

DISPLAY_NAME_MAP = {
    "age": "Age",
    "gender": "Gender",
    "occupation": "Occupation",
    "bmi": "BMI",
    "sleep_duration_hrs": "Sleep duration",
    "sleep_latency_mins": "Sleep latency",
    "wake_episodes_per_night": "Wake episodes per night",
    "caffeine_mg_before_bed": "Caffeine before bed",
    "alcohol_units_before_bed": "Alcohol before bed",
    "screen_time_before_bed_mins": "Screen time before bed",
    "exercise_day": "Exercise day",
    "steps_that_day": "Steps that day",
    "nap_duration_mins": "Nap duration",
    "stress_score": "Stress score",
    "work_hours_that_day": "Work hours that day",
    "chronotype": "Chronotype",
    "mental_health_condition": "Mental health condition",
    "heart_rate_resting_bpm": "Resting heart rate",
    "sleep_aid_used": "Sleep aid used",
    "shift_work": "Shift work",
    "room_temperature_celsius": "Room temperature",
    "weekend_sleep_diff_hrs": "Weekend sleep difference",
    "season": "Season",
    "day_type": "Day type",
}


def make_prediction_id() -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    suffix = uuid.uuid4().hex[:6]
    return f"pred_{stamp}_{suffix}"


def clamp_score(score: float, lower: float = 0.0, upper: float = 100.0) -> float:
    if not math.isfinite(score):
        raise ValueError("Prediction is not finite.")
    return float(min(max(score, lower), upper))


def assign_performance_band(score: float) -> str:
    if score < 50:
        return "low"
    if score < 70:
        return "moderate"
    if score < 85:
        return "good"
    return "high"


def summarize_input_quality(missing_inputs: list[str]) -> tuple[str, list[str]]:
    missing_count = len(missing_inputs)
    warnings: list[str] = []

    if missing_count <= 3:
        quality = "high"
    elif missing_count <= 8:
        quality = "medium"
        warnings.append(
            "Some optional inputs were missing and were imputed by the preprocessing pipeline."
        )
    else:
        quality = "low"
        warnings.append(
            "Many optional inputs were missing. Prediction reliability may be lower."
        )

    return quality, warnings


def to_missing_value(value: Any) -> Any:
    if value is None:
        return np.nan
    return value


def display_feature_name(feature: str) -> str:
    return DISPLAY_NAME_MAP.get(feature, feature.replace("_", " ").title())


def infer_input_feature(transformed_feature: str, input_features: list[str]) -> str:
    name = transformed_feature
    if "__" in name:
        name = name.split("__", 1)[1]

    for feature in sorted(input_features, key=len, reverse=True):
        if name == feature or name.startswith(f"{feature}_"):
            return feature
    return name

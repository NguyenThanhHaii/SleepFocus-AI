"""Input normalization helpers for API schemas."""

from __future__ import annotations

from typing import Any


_CHOICE_MAPS: dict[str, dict[str, str]] = {
    "gender": {
        "male": "Male",
        "female": "Female",
        "other": "Other",
    },
    "chronotype": {
        "morning": "Morning",
        "neutral": "Neutral",
        "intermediate": "Neutral",
        "evening": "Evening",
    },
    "mental_health_condition": {
        "healthy": "Healthy",
        "none": "Healthy",
        "no": "Healthy",
        "anxiety": "Anxiety",
        "depression": "Depression",
        "both": "Both",
    },
    "season": {
        "spring": "Spring",
        "summer": "Summer",
        "autumn": "Autumn",
        "fall": "Autumn",
        "winter": "Winter",
    },
    "day_type": {
        "weekday": "Weekday",
        "weekend": "Weekend",
    },
    "occupation": {
        "doctor": "Doctor",
        "driver": "Driver",
        "freelancer": "Freelancer",
        "homemaker": "Homemaker",
        "lawyer": "Lawyer",
        "manager": "Manager",
        "nurse": "Nurse",
        "retired": "Retired",
        "sales": "Sales",
        "software engineer": "Software Engineer",
        "student": "Student",
        "teacher": "Teacher",
    },
}


def blank_to_none(value: Any) -> Any:
    if value is None:
        return None
    if isinstance(value, str):
        stripped = value.strip()
        return stripped if stripped else None
    return value


def normalize_choice(field_name: str, value: Any) -> Any:
    value = blank_to_none(value)
    if value is None or not isinstance(value, str):
        return value
    mapping = _CHOICE_MAPS.get(field_name, {})
    return mapping.get(value.strip().lower(), value.strip())


def normalize_binary(value: Any) -> Any:
    value = blank_to_none(value)
    if value is None:
        return None
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in {"1", "true", "yes", "y"}:
            return 1
        if lowered in {"0", "false", "no", "n"}:
            return 0
    return value

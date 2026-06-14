"""Manual API smoke test for a running SleepFocus-AI backend server."""

from __future__ import annotations

import json
from urllib import request as urllib_request
from urllib.error import HTTPError, URLError

BASE_URL = "http://127.0.0.1:8000"

SAMPLE_PAYLOAD = {
    "age": 28,
    "gender": "Male",
    "occupation": "Software Engineer",
    "bmi": 23.5,
    "sleep_duration_hrs": 7.2,
    "sleep_latency_mins": 18,
    "wake_episodes_per_night": 1,
    "caffeine_mg_before_bed": 60,
    "alcohol_units_before_bed": 0,
    "screen_time_before_bed_mins": 70,
    "exercise_day": 1,
    "steps_that_day": 8500,
    "nap_duration_mins": 20,
    "stress_score": 4,
    "work_hours_that_day": 8,
    "chronotype": "Morning",
    "mental_health_condition": "Healthy",
    "heart_rate_resting_bpm": 62,
    "sleep_aid_used": 0,
    "shift_work": 0,
    "room_temperature_celsius": 24,
    "weekend_sleep_diff_hrs": 0.5,
    "season": "Summer",
    "day_type": "Weekday",
}


def get_json(path: str) -> dict:
    with urllib_request.urlopen(BASE_URL + path, timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def post_json(path: str, payload: dict) -> dict:
    body = json.dumps(payload).encode("utf-8")
    req = urllib_request.Request(
        BASE_URL + path,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib_request.urlopen(req, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def main() -> None:
    try:
        print("/health")
        print(json.dumps(get_json("/health"), indent=2))
        print("/model-info")
        print(json.dumps(get_json("/model-info"), indent=2))
        print("/predict")
        print(json.dumps(post_json("/predict", SAMPLE_PAYLOAD), indent=2))
        print("/explain")
        print(json.dumps(post_json("/explain", SAMPLE_PAYLOAD), indent=2))
    except HTTPError as exc:
        print(exc.read().decode("utf-8"))
        raise
    except URLError as exc:
        raise RuntimeError("Backend server is not reachable. Start uvicorn first.") from exc


if __name__ == "__main__":
    main()

"""Full API contract test suite for SleepFocus-AI Stage 8 backend.

Compatible with both default FastAPI 422 responses and the project's normalized error envelope.

Run while the FastAPI server is already running:

    python scripts/test_stage8_api_full_coverage.py

Optional:

    python scripts/test_stage8_api_full_coverage.py --base-url http://127.0.0.1:8001
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass
from typing import Any, Callable

import requests


DEFAULT_BASE_URL = "http://127.0.0.1:8000"
TIMEOUT_SECONDS = 15

REQUIRED_FIELDS = {"sleep_duration_hrs", "exercise_day", "stress_score"}
EXCLUDED_DEPLOYMENT_FEATURES = {
    "sleep_quality_score",
    "rem_percentage",
    "deep_sleep_percentage",
}

MINIMAL_PAYLOAD: dict[str, Any] = {
    "sleep_duration_hrs": 7.2,
    "exercise_day": 1,
    "stress_score": 4,
}

FULL_PAYLOAD: dict[str, Any] = {
    "age": 28,
    "gender": "Male",
    "occupation": "Software Engineer",
    "bmi": 23.5,
    "sleep_duration_hrs": 6.8,
    "sleep_latency_mins": 20,
    "wake_episodes_per_night": 1,
    "caffeine_mg_before_bed": 80,
    "alcohol_units_before_bed": 0,
    "screen_time_before_bed_mins": 60,
    "exercise_day": 1,
    "steps_that_day": 8000,
    "nap_duration_mins": 20,
    "stress_score": 5,
    "work_hours_that_day": 8,
    "chronotype": "Morning",
    "mental_health_condition": "Healthy",
    "heart_rate_resting_bpm": 68,
    "sleep_aid_used": 0,
    "shift_work": 0,
    "room_temperature_celsius": 24,
    "weekend_sleep_diff_hrs": 0.8,
    "season": "Summer",
    "day_type": "Weekday",
}

NORMALIZED_PAYLOAD: dict[str, Any] = {
    "age": 35,
    "gender": " male ",
    "occupation": "software engineer",
    "bmi": 24.1,
    "sleep_duration_hrs": 7.5,
    "sleep_latency_mins": 15,
    "wake_episodes_per_night": 1,
    "caffeine_mg_before_bed": 20,
    "alcohol_units_before_bed": 0,
    "screen_time_before_bed_mins": 45,
    "exercise_day": "yes",
    "steps_that_day": 9000,
    "nap_duration_mins": 0,
    "stress_score": 3,
    "work_hours_that_day": 8,
    "chronotype": "intermediate",
    "mental_health_condition": "none",
    "heart_rate_resting_bpm": 65,
    "sleep_aid_used": "no",
    "shift_work": False,
    "room_temperature_celsius": 23,
    "weekend_sleep_diff_hrs": 0.5,
    "season": "fall",
    "day_type": "weekday",
}


@dataclass
class TestResult:
    name: str
    passed: bool
    details: str = ""


def pretty_json(data: Any) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True)


def request_json(method: str, url: str, **kwargs: Any) -> requests.Response:
    return requests.request(method, url, timeout=TIMEOUT_SECONDS, **kwargs)


def assert_condition(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def assert_status(response: requests.Response, expected: int) -> dict[str, Any]:
    assert_condition(
        response.status_code == expected,
        f"Expected HTTP {expected}, got {response.status_code}. Body: {response.text}",
    )
    if response.text:
        return response.json()
    return {}


def assert_prediction_response(data: dict[str, Any], expected_quality: str | None = None) -> None:
    required_keys = {
        "prediction_id",
        "predicted_cognitive_performance_score",
        "performance_band",
        "estimated_error_mae",
        "estimated_score_range",
        "uncertainty_note",
        "model_role",
        "scenario",
        "model_family",
        "input_feature_count",
        "missing_input_count",
        "missing_inputs",
        "input_quality",
        "warnings",
        "disclaimer",
    }
    missing_keys = required_keys - set(data)
    assert_condition(not missing_keys, f"Prediction response missing keys: {sorted(missing_keys)}")

    score = float(data["predicted_cognitive_performance_score"])
    error_mae = float(data["estimated_error_mae"])
    score_range = data["estimated_score_range"]
    lower = float(score_range["lower"])
    upper = float(score_range["upper"])

    assert_condition(0 <= score <= 100, f"Prediction score out of range: {score}")
    assert_condition(error_mae > 0, f"estimated_error_mae must be positive, got {error_mae}")
    assert_condition(lower <= score <= upper, f"Estimated range does not contain score: {lower}, {score}, {upper}")
    assert_condition(0 <= lower <= 100, f"Range lower bound out of 0-100 after clipping: {lower}")
    assert_condition(0 <= upper <= 100, f"Range upper bound out of 0-100 after clipping: {upper}")
    assert_condition(data["performance_band"] in {"low", "moderate", "good", "high"}, "Invalid performance band")
    assert_condition(data["model_role"] == "prototype_candidate", f"Unexpected model_role: {data['model_role']}")
    assert_condition(data["scenario"] == "deployable_feature", f"Unexpected scenario: {data['scenario']}")
    assert_condition(data["input_feature_count"] == 24, f"Unexpected input_feature_count: {data['input_feature_count']}")
    assert_condition(isinstance(data["missing_inputs"], list), "missing_inputs must be a list")
    assert_condition(isinstance(data["warnings"], list), "warnings must be a list")
    assert_condition("not medical" in data["disclaimer"].lower(), "Disclaimer should mention non-medical use")
    assert_condition("not a guaranteed confidence interval" in data["uncertainty_note"].lower(), "Uncertainty note should avoid CI claim")

    if expected_quality is not None:
        assert_condition(data["input_quality"] == expected_quality, f"Expected input_quality={expected_quality}, got {data['input_quality']}")


def run_case(name: str, fn: Callable[[], str]) -> TestResult:
    try:
        details = fn()
        return TestResult(name=name, passed=True, details=details)
    except Exception as exc:  # noqa: BLE001 - test runner must capture all failures
        return TestResult(name=name, passed=False, details=str(exc))


def test_health(base_url: str) -> str:
    response = request_json("GET", f"{base_url}/health")
    data = assert_status(response, 200)
    assert_condition(data["status"] == "ok", f"Unexpected health status: {data}")
    assert_condition(data["model_loaded"] is True, "Model must be loaded")
    assert_condition(data["model_role"] == "prototype_candidate", "API must use deployable model role")
    assert_condition(data["scenario"] == "deployable_feature", "API must use deployable_feature")
    return "health ok"


def test_model_info(base_url: str) -> str:
    response = request_json("GET", f"{base_url}/model-info")
    data = assert_status(response, 200)
    assert_condition(data["model_artifact"] == "deployable_model_bundle.joblib", "Wrong model artifact")
    assert_condition(data["model_role"] == "prototype_candidate", "Wrong model role")
    assert_condition(data["scenario"] == "deployable_feature", "Wrong scenario")
    assert_condition(set(data["required_fields"]) == REQUIRED_FIELDS, f"Wrong required_fields: {data['required_fields']}")
    assert_condition(EXCLUDED_DEPLOYMENT_FEATURES <= set(data["feature_policy"]["excluded_from_deployment"]), "Excluded feature policy incomplete")
    assert_condition(EXCLUDED_DEPLOYMENT_FEATURES.isdisjoint(set(data["input_features"])), "Deployment input features include excluded features")
    metrics = data["metrics"]
    for key in ["test_mae", "test_rmse", "test_r2"]:
        assert_condition(key in metrics and isinstance(metrics[key], (int, float)), f"Missing metric: {key}")
    uncertainty_policy = data.get("uncertainty_policy", {})
    assert_condition(isinstance(uncertainty_policy, dict), "uncertainty_policy must be an object")
    assert_condition(float(uncertainty_policy.get("estimated_error_mae", 0)) > 0, "Missing or invalid uncertainty estimated_error_mae")
    assert_condition("range_method" in uncertainty_policy, "Missing uncertainty range_method")
    assert_condition("note" in uncertainty_policy, "Missing uncertainty note")
    assert_condition("not a guaranteed confidence interval" in str(uncertainty_policy.get("note", "")).lower(), "Uncertainty note should avoid CI claim")
    return "model-info ok"


def test_openapi(base_url: str) -> str:
    response = request_json("GET", f"{base_url}/openapi.json")
    data = assert_status(response, 200)
    paths = data.get("paths", {})
    for path in ["/health", "/model-info", "/predict", "/explain"]:
        assert_condition(path in paths, f"Missing OpenAPI path: {path}")
    return "openapi ok"


def post_predict(base_url: str, payload: dict[str, Any], expected_status: int = 200) -> dict[str, Any]:
    response = request_json("POST", f"{base_url}/predict", json=payload)
    return assert_status(response, expected_status)


def post_explain(base_url: str, payload: dict[str, Any], expected_status: int = 200) -> dict[str, Any]:
    response = request_json("POST", f"{base_url}/explain", json=payload)
    return assert_status(response, expected_status)


def test_predict_minimal(base_url: str) -> str:
    data = post_predict(base_url, MINIMAL_PAYLOAD)
    assert_prediction_response(data, expected_quality="low")
    assert_condition(data["missing_input_count"] == 21, f"Expected 21 missing inputs, got {data['missing_input_count']}")
    assert_condition(data["warnings"], "Minimal payload should return reliability warning")
    return f"minimal predict ok: score={data['predicted_cognitive_performance_score']} quality={data['input_quality']}"


def test_predict_full(base_url: str) -> str:
    data = post_predict(base_url, FULL_PAYLOAD)
    assert_prediction_response(data, expected_quality="high")
    assert_condition(data["missing_input_count"] == 0, "Full payload should have no missing inputs")
    assert_condition(data["missing_inputs"] == [], "Full payload missing_inputs should be empty")
    assert_condition(data["warnings"] == [], "Full payload warnings should be empty")
    return f"full predict ok: score={data['predicted_cognitive_performance_score']} range={data['estimated_score_range']}"


def test_predict_normalized_values(base_url: str) -> str:
    data = post_predict(base_url, NORMALIZED_PAYLOAD)
    assert_prediction_response(data, expected_quality="high")
    assert_condition(data["missing_input_count"] == 0, "Normalized payload should be complete")
    return "normalization predict ok"


def test_explain_full(base_url: str) -> str:
    data = post_explain(base_url, FULL_PAYLOAD)
    assert_prediction_response(data, expected_quality="high")
    assert_condition(data["explanation_method"] in {"shap_tree_explainer", "unavailable"}, f"Unexpected explanation method: {data['explanation_method']}")
    assert_condition("explanation_note" in data, "Missing explanation_note")
    if data["explanation_method"] != "unavailable":
        assert_condition(len(data["top_positive_factors"]) > 0, "Expected positive factors")
        assert_condition(len(data["top_negative_factors"]) > 0, "Expected negative factors")
        for factor in data["top_positive_factors"] + data["top_negative_factors"]:
            assert_condition({"feature", "display_name", "contribution", "direction"} <= set(factor), f"Bad factor schema: {factor}")
            assert_condition(math.isfinite(float(factor["contribution"])), f"Contribution not finite: {factor}")
    return f"explain ok: method={data['explanation_method']}"


def test_explain_minimal(base_url: str) -> str:
    data = post_explain(base_url, MINIMAL_PAYLOAD)
    assert_prediction_response(data, expected_quality="low")
    assert_condition(data["missing_input_count"] == 21, "Minimal explain should report missing inputs")
    return f"minimal explain ok: method={data['explanation_method']}"


def extract_validation_details(data: dict[str, Any]) -> list[dict[str, Any]]:
    """Support both FastAPI default validation and the project's normalized error envelope."""
    if "detail" in data:
        detail = data["detail"]
        return detail if isinstance(detail, list) else [{"issue": str(detail)}]

    error = data.get("error")
    if isinstance(error, dict):
        details = error.get("details", [])
        if isinstance(details, list):
            return details
        return [{"issue": str(details)}]

    raise AssertionError(f"Validation response missing recognized error details: {data}")


def assert_validation_error(data: dict[str, Any], expected_field: str | None = None) -> None:
    details = extract_validation_details(data)
    assert_condition(len(details) > 0, f"Validation error has empty details: {data}")
    if expected_field is not None:
        fields = {str(item.get("field", "")) for item in details if isinstance(item, dict)}
        assert_condition(expected_field in fields or expected_field in pretty_json(data), f"Validation error should mention {expected_field}: {data}")


def test_validation_missing_required(base_url: str) -> str:
    payload = {"sleep_duration_hrs": 7.2, "exercise_day": 1}
    data = post_predict(base_url, payload, expected_status=422)
    assert_validation_error(data, "stress_score")
    return "missing required field rejected"


def test_validation_sleep_duration_range(base_url: str) -> str:
    payload = dict(MINIMAL_PAYLOAD, sleep_duration_hrs=30)
    data = post_predict(base_url, payload, expected_status=422)
    assert_validation_error(data, "sleep_duration_hrs")
    return "out-of-range sleep_duration rejected"


def test_validation_stress_range(base_url: str) -> str:
    payload = dict(MINIMAL_PAYLOAD, stress_score=-1)
    data = post_predict(base_url, payload, expected_status=422)
    assert_validation_error(data, "stress_score")
    return "out-of-range stress_score rejected"


def test_validation_binary(base_url: str) -> str:
    payload = dict(MINIMAL_PAYLOAD, exercise_day=2)
    data = post_predict(base_url, payload, expected_status=422)
    assert_validation_error(data, "exercise_day")
    return "invalid binary value rejected"


def test_validation_invalid_enum(base_url: str) -> str:
    payload = dict(FULL_PAYLOAD, chronotype="NightOwl")
    data = post_predict(base_url, payload, expected_status=422)
    assert_validation_error(data, "chronotype")
    return "invalid enum rejected"


def test_validation_extra_forbidden_feature(base_url: str) -> str:
    payload = dict(MINIMAL_PAYLOAD, sleep_quality_score=90)
    data = post_predict(base_url, payload, expected_status=422)
    assert_validation_error(data, "sleep_quality_score")
    return "forbidden full-feature input rejected"


def test_validation_wrong_type(base_url: str) -> str:
    payload = dict(MINIMAL_PAYLOAD, sleep_duration_hrs="seven")
    data = post_predict(base_url, payload, expected_status=422)
    assert_validation_error(data, "sleep_duration_hrs")
    return "wrong type rejected"


def test_invalid_route(base_url: str) -> str:
    response = request_json("GET", f"{base_url}/does-not-exist")
    assert_status(response, 404)
    return "404 route ok"


def build_cases(base_url: str) -> list[tuple[str, Callable[[], str]]]:
    return [
        ("GET /health", lambda: test_health(base_url)),
        ("GET /model-info", lambda: test_model_info(base_url)),
        ("GET /openapi.json", lambda: test_openapi(base_url)),
        ("POST /predict minimal payload", lambda: test_predict_minimal(base_url)),
        ("POST /predict full payload", lambda: test_predict_full(base_url)),
        ("POST /predict normalized values", lambda: test_predict_normalized_values(base_url)),
        ("POST /explain full payload", lambda: test_explain_full(base_url)),
        ("POST /explain minimal payload", lambda: test_explain_minimal(base_url)),
        ("Validation: missing required field", lambda: test_validation_missing_required(base_url)),
        ("Validation: sleep_duration out of range", lambda: test_validation_sleep_duration_range(base_url)),
        ("Validation: stress_score out of range", lambda: test_validation_stress_range(base_url)),
        ("Validation: invalid binary value", lambda: test_validation_binary(base_url)),
        ("Validation: invalid enum value", lambda: test_validation_invalid_enum(base_url)),
        ("Validation: forbidden full-feature input", lambda: test_validation_extra_forbidden_feature(base_url)),
        ("Validation: wrong data type", lambda: test_validation_wrong_type(base_url)),
        ("GET invalid route", lambda: test_invalid_route(base_url)),
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description="Run full API contract tests for SleepFocus-AI Stage 8 backend.")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help=f"Backend base URL. Default: {DEFAULT_BASE_URL}")
    args = parser.parse_args()

    base_url = args.base_url.rstrip("/")
    print(f"[SleepFocus-AI] Full API test suite")
    print(f"Base URL: {base_url}")
    print()

    results: list[TestResult] = []
    for name, fn in build_cases(base_url):
        result = run_case(name, fn)
        results.append(result)
        prefix = "[PASS]" if result.passed else "[FAIL]"
        print(f"{prefix} {result.name}")
        if result.details:
            print(f"       {result.details}")

    passed = sum(result.passed for result in results)
    total = len(results)
    failed = total - passed
    print()
    print(f"Summary: {passed}/{total} passed, {failed} failed")

    if failed:
        print("\nFailed cases:")
        for result in results:
            if not result.passed:
                print(f"- {result.name}: {result.details}")
        return 1

    print("[SleepFocus-AI] Full API test suite passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

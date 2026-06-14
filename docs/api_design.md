# SleepFocus-AI API Design

## 1. Purpose

This document describes the Stage 8 backend API for SleepFocus-AI. The API serves a deployable machine learning model that predicts `cognitive_performance_score` from sleep and lifestyle inputs.

The API is designed for a React frontend prototype and for reproducible project evaluation. It includes request validation, prediction uncertainty reporting, SHAP-based explanation, model governance metadata, and non-medical disclaimers.

## 2. Model governance

The API default model is the deployable prototype model:

```text
models/final/deployable_model_bundle.joblib
models/final/deployable_model_metadata.json
models/final/deployable_model_feature_names.json
```

Expected model metadata:

```text
model_role = prototype_candidate
scenario   = deployable_feature
default_backend_model = true
```

The research benchmark model is retained for evaluation and reporting:

```text
models/final/best_model_bundle.joblib
```

The benchmark model should not be used as the default backend model because it uses the `full_feature` scenario and may depend strongly on rule-derived or hard-to-collect features.

## 3. Feature policy

The deployable API excludes these fields:

```text
sleep_quality_score
rem_percentage
deep_sleep_percentage
```

Rationale:

- `sleep_quality_score` may be a composite or rule-derived feature.
- `rem_percentage` and `deep_sleep_percentage` may require wearables or sleep-stage estimation.
- The deployable model should support a lightweight user-facing prototype.

If any excluded field is sent to `/predict` or `/explain`, the API rejects the request with `VALIDATION_ERROR`.

## 4. Architecture

```text
Client / React frontend
        ↓
FastAPI routes
        ↓
Pydantic request validation
        ↓
Input normalization
        ↓
ModelService
        ↓
Deployable preprocessing pipeline + model
        ↓
Prediction score + score band + uncertainty estimate
        ↓
Optional ExplanationService using SHAP
        ↓
JSON response
```

Backend files:

```text
app/backend/
├── main.py
├── config.py
├── schemas.py
├── model_service.py
├── explanation_service.py
├── validation.py
├── utils.py
├── exceptions.py
└── README.md
```

| File | Responsibility |
|---|---|
| `main.py` | FastAPI app, route registration, CORS, exception handlers |
| `config.py` | Project paths, model paths, API configuration |
| `schemas.py` | Pydantic request and response schemas |
| `model_service.py` | Load model, convert request to DataFrame, predict, map bands, report uncertainty |
| `explanation_service.py` | SHAP-based local explanation |
| `validation.py` | Input normalization and validation helpers |
| `utils.py` | Common utility functions |
| `exceptions.py` | Standardized error response handling |

## 5. Endpoint summary

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Service and model health check |
| `GET` | `/model-info` | Model metadata, metrics, feature policy, and input schema summary |
| `POST` | `/predict` | Predict cognitive performance score |
| `POST` | `/explain` | Predict and return local SHAP feature contributions |

## 6. `GET /health`

### Purpose

Checks whether the API is running and whether the deployable model loaded successfully.

### Example response

```json
{
  "status": "ok",
  "service": "SleepFocus-AI Backend",
  "model_loaded": true,
  "model_role": "prototype_candidate",
  "scenario": "deployable_feature",
  "version": "1.0.0",
  "load_error": null
}
```

### Frontend use

Use this endpoint to show whether backend connectivity is available.

## 7. `GET /model-info`

### Purpose

Returns model identity, target, metrics, feature policy, required fields, optional fields, and limitations.

### Example response

```json
{
  "project": "SleepFocus-AI",
  "target": "cognitive_performance_score",
  "model_role": "prototype_candidate",
  "scenario": "deployable_feature",
  "model_family": "boosting_tree_ensemble",
  "model_artifact": "deployable_model_bundle.joblib",
  "metrics": {
    "test_mae": 6.885040411474725,
    "test_rmse": 8.642866344901416,
    "test_r2": 0.8490445276980432
  },
  "feature_policy": {
    "excluded_from_deployment": [
      "sleep_quality_score",
      "rem_percentage",
      "deep_sleep_percentage"
    ],
    "reason": "Avoids rule-derived or hard-to-collect features for prototype deployment."
  },
  "input_features": [
    "age",
    "gender",
    "occupation",
    "bmi",
    "sleep_duration_hrs",
    "sleep_latency_mins",
    "wake_episodes_per_night",
    "caffeine_mg_before_bed",
    "alcohol_units_before_bed",
    "screen_time_before_bed_mins",
    "exercise_day",
    "steps_that_day",
    "nap_duration_mins",
    "stress_score",
    "work_hours_that_day",
    "chronotype",
    "mental_health_condition",
    "heart_rate_resting_bpm",
    "sleep_aid_used",
    "shift_work",
    "room_temperature_celsius",
    "weekend_sleep_diff_hrs",
    "season",
    "day_type"
  ],
  "required_fields": [
    "sleep_duration_hrs",
    "exercise_day",
    "stress_score"
  ],
  "optional_fields": [
    "age",
    "gender",
    "occupation",
    "bmi",
    "sleep_latency_mins",
    "wake_episodes_per_night",
    "caffeine_mg_before_bed",
    "alcohol_units_before_bed",
    "screen_time_before_bed_mins",
    "steps_that_day",
    "nap_duration_mins",
    "work_hours_that_day",
    "chronotype",
    "mental_health_condition",
    "heart_rate_resting_bpm",
    "sleep_aid_used",
    "shift_work",
    "room_temperature_celsius",
    "weekend_sleep_diff_hrs",
    "season",
    "day_type"
  ],
  "limitations": [
    "Synthetic dataset",
    "Not for medical diagnosis",
    "Not a replacement for healthcare professionals",
    "Prediction is an educational prototype output"
  ]
}
```

## 8. `POST /predict`

### Purpose

Predicts `cognitive_performance_score` for one input record.

### Required fields

```text
sleep_duration_hrs
exercise_day
stress_score
```

### Optional fields

All other deployable features are optional. Missing optional values are imputed by the preprocessing pipeline.

### Minimal request

```json
{
  "sleep_duration_hrs": 7.2,
  "exercise_day": 1,
  "stress_score": 4
}
```

### Full request

```json
{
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
  "day_type": "Weekday"
}
```

### Response

```json
{
  "prediction_id": "pred_20260614_105708_2d2bb3",
  "predicted_cognitive_performance_score": 85.8871,
  "performance_band": "high",
  "estimated_error_mae": 6.885,
  "estimated_score_range": {
    "lower": 79.0021,
    "upper": 92.7721
  },
  "uncertainty_note": "This range is based on the model's average test error and is not a guaranteed confidence interval.",
  "model_role": "prototype_candidate",
  "scenario": "deployable_feature",
  "model_family": "boosting_tree_ensemble",
  "input_feature_count": 24,
  "missing_input_count": 0,
  "missing_inputs": [],
  "input_quality": "high",
  "warnings": [],
  "disclaimer": "This prediction is for educational and research purposes only. It is not medical diagnosis, clinical advice, or a replacement for healthcare professionals."
}
```

## 9. Score band policy

The model returns a continuous score from 0 to 100. The API also maps the score to an interpretive band:

| Score range | Band |
|---:|---|
| `< 50` | `low` |
| `50–69.99` | `moderate` |
| `70–84.99` | `good` |
| `>= 85` | `high` |

These bands are interpretive labels only. They are not medical categories.

## 10. Uncertainty policy

The API reports a typical model error based on the deployable model's test MAE.

Example:

```text
Estimated cognitive performance score: 85.89 / 100
Typical error: ±6.89
Estimated range: 79.00 – 92.78
```

Computation:

```text
lower = prediction - test_mae
upper = prediction + test_mae
```

The range is clipped to `[0, 100]` when necessary.

Important interpretation:

```text
The estimated range is based on the model's average test error. It is not a guaranteed confidence interval.
```

Frontend should present this as an approximate reference range, not as a certainty guarantee.

## 11. Missing input policy

The API supports missing optional fields.

Missing optional values are processed as follows:

```text
missing optional field → NaN → preprocessing pipeline imputer → prediction
```

The API returns input quality metadata:

```json
{
  "missing_input_count": 21,
  "missing_inputs": ["age", "gender", "occupation"],
  "input_quality": "low",
  "warnings": [
    "Many optional inputs were missing. Prediction reliability may be lower."
  ]
}
```

Frontend behavior:

| `input_quality` | Recommended UI behavior |
|---|---|
| `high` | Show normal result |
| `medium` | Show mild warning |
| `low` | Show clear warning that prediction reliability may be lower |

## 12. `POST /explain`

### Purpose

Returns prediction output plus local feature-contribution explanation.

### Request

Same request schema as `/predict`.

### Response

```json
{
  "prediction_id": "pred_20260614_105731_cf72ea",
  "predicted_cognitive_performance_score": 85.8871,
  "performance_band": "high",
  "estimated_error_mae": 6.885,
  "estimated_score_range": {
    "lower": 79.0021,
    "upper": 92.7721
  },
  "uncertainty_note": "This range is based on the model's average test error and is not a guaranteed confidence interval.",
  "model_role": "prototype_candidate",
  "scenario": "deployable_feature",
  "model_family": "boosting_tree_ensemble",
  "input_feature_count": 24,
  "missing_input_count": 0,
  "missing_inputs": [],
  "input_quality": "high",
  "warnings": [],
  "disclaimer": "This prediction is for educational and research purposes only. It is not medical diagnosis, clinical advice, or a replacement for healthcare professionals.",
  "explanation_method": "shap_tree_explainer",
  "top_positive_factors": [
    {
      "feature": "sleep_duration_hrs",
      "display_name": "Sleep duration",
      "contribution": 7.313,
      "direction": "increases_prediction"
    }
  ],
  "top_negative_factors": [
    {
      "feature": "room_temperature_celsius",
      "display_name": "Room temperature",
      "contribution": -1.5114,
      "direction": "decreases_prediction"
    }
  ],
  "explanation_note": "Feature contributions explain this model prediction only and do not imply causal effects."
}
```

If explanation fails, the API should not break prediction behavior. It may return `explanation_method = "unavailable"` with empty factor lists and a clear explanation note.

## 13. Request validation

### Numeric constraints

| Field | Required | Range / rule |
|---|---:|---|
| `sleep_duration_hrs` | Yes | 0–14 |
| `exercise_day` | Yes | 0 or 1 |
| `stress_score` | Yes | 0–10 |
| `age` | No | 18–90 |
| `bmi` | No | Reasonable numeric range configured in schema |
| `sleep_latency_mins` | No | 0–240 |
| `wake_episodes_per_night` | No | 0–20 |
| `caffeine_mg_before_bed` | No | 0–1000 |
| `alcohol_units_before_bed` | No | 0–20 |
| `screen_time_before_bed_mins` | No | 0–600 |
| `steps_that_day` | No | Non-negative |
| `nap_duration_mins` | No | 0–300 |
| `work_hours_that_day` | No | 0–24 |
| `heart_rate_resting_bpm` | No | Reasonable numeric range configured in schema |
| `sleep_aid_used` | No | 0 or 1 |
| `shift_work` | No | 0 or 1 |
| `room_temperature_celsius` | No | 5–40 |
| `weekend_sleep_diff_hrs` | No | Reasonable numeric range configured in schema |

### Categorical constraints

| Field | Required | Accepted values / behavior |
|---|---:|---|
| `gender` | No | Normalized enum/string |
| `occupation` | No | Non-empty string |
| `chronotype` | No | `Morning`, `Neutral`, `Evening` |
| `mental_health_condition` | No | `Healthy`, `Anxiety`, `Depression`, `Both` |
| `season` | No | `Spring`, `Summer`, `Autumn`, `Winter` |
| `day_type` | No | `Weekday`, `Weekend` |

The API may normalize common variants, such as whitespace and casing, where supported by the backend schema.

## 14. Error response contract

### Validation error

Example invalid request:

```json
{
  "sleep_duration_hrs": 30,
  "exercise_day": 1,
  "stress_score": 4
}
```

Example response:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed.",
    "details": [
      {
        "field": "sleep_duration_hrs",
        "issue": "Input should be less than or equal to 14",
        "type": "less_than_equal"
      }
    ]
  }
}
```

### Error codes

| HTTP status | Code | Meaning | Frontend action |
|---:|---|---|---|
| 422 | `VALIDATION_ERROR` | Invalid field, missing required field, wrong type, invalid enum, or forbidden extra input | Highlight invalid input field |
| 500 | `MODEL_NOT_LOADED` | Model artifacts are missing or failed to load | Show system error |
| 500 | `PREDICTION_ERROR` | Model prediction failed | Show system error and ask user to retry |
| 500 | `EXPLANATION_ERROR` | Explanation failed | Show prediction without explanation if possible |
| 404 | `Not Found` | Endpoint does not exist | Developer integration error |

## 15. Forbidden fields

The API rejects full-feature-only fields:

```json
{
  "sleep_duration_hrs": 7.2,
  "exercise_day": 1,
  "stress_score": 4,
  "sleep_quality_score": 90
}
```

Expected response:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed.",
    "details": [
      {
        "field": "sleep_quality_score",
        "issue": "Extra inputs are not permitted",
        "type": "extra_forbidden"
      }
    ]
  }
}
```

## 16. API testing

### Basic smoke test

```powershell
python scripts\test_backend_api.py
```

### Full API contract test

```powershell
python scripts\test_stage8_api_full_coverage.py
```

Expected final output:

```text
Summary: 16/16 passed, 0 failed
[SleepFocus-AI] Full API test suite passed.
```

### Stage validation

```powershell
python scripts\validate_stage8.py
```

Expected output:

```text
[OK] Stage 8 source files and model artifacts exist.
[OK] Deployable model metadata is valid.
[OK] Backend API runtime checks passed.
[SleepFocus-AI] Stage 8 validation passed.
```

## 17. Security and privacy notes

This prototype does not implement authentication, user accounts, persistent storage, or audit logging. It should not be deployed publicly without additional security controls.

Recommended future controls:

- CORS restricted to trusted frontend origins.
- Rate limiting.
- Request size limits.
- No sensitive input logging by default.
- HTTPS in production.
- Clear non-medical disclaimer in frontend.

## 18. Frontend integration guidance

React frontend should:

1. Load `/model-info` when the app starts.
2. Build the form using required and optional fields.
3. Submit user input to `/predict`.
4. Display score, performance band, estimated range, input quality, warnings, and disclaimer.
5. Call `/explain` when the user asks to see why the model predicted that score.
6. Render validation errors beside the relevant form fields.
7. Make clear that predictions are estimates and not medical advice.

## 19. Definition of done for Stage 8 API

Stage 8 is complete when:

```text
[✓] API loads deployable model by default
[✓] /health works
[✓] /model-info works
[✓] /predict works with minimal and full requests
[✓] /explain works or fails gracefully
[✓] Missing optional inputs are handled and reported
[✓] Estimated error and estimated score range are returned
[✓] Validation errors use the standard error contract
[✓] Forbidden full-feature fields are rejected
[✓] Full API test suite passes
[✓] API usage documentation is available
```

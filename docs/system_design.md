# SleepFocus-AI System Design

## Stage 8 scope

Stage 8 implements the backend API that serves the deployable model. It does not implement the React frontend, production deployment, authentication, or persistent user storage.

## Architecture

```text
React frontend
    ↓ HTTP JSON
FastAPI backend
    ↓ Pydantic validation
ModelService
    ↓ preprocessing pipeline
Deployable ML model
    ↓ prediction
Prediction response
```

Optional explanation flow:

```text
React frontend
    ↓ POST /explain
FastAPI backend
    ↓ Pydantic validation
ModelService prediction
    ↓ transformed input
ExplanationService SHAP
    ↓ grouped feature contributions
Explanation response
```

## Backend package structure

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

## Service responsibilities

| Component | Responsibility |
|---|---|
| `main.py` | FastAPI app, routes, CORS, exception handlers |
| `schemas.py` | Request and response contracts |
| `model_service.py` | Load deployable artifact, create DataFrame, preprocess, predict |
| `explanation_service.py` | Local SHAP explanation for one prediction |
| `validation.py` | Normalize text, binary fields, blanks |
| `exceptions.py` | Standard validation error response |
| `utils.py` | Prediction id, score bands, display names, quality warnings |

## Model artifact flow

Stage 4 exports two model roles:

```text
best_model_bundle.joblib        → research benchmark, full_feature
deployable_model_bundle.joblib  → prototype candidate, deployable_feature
```

Stage 8 loads only:

```text
models/final/deployable_model_bundle.joblib
models/final/deployable_model_metadata.json
models/final/deployable_model_feature_names.json
```

## Missing input policy

The API requires only core fields:

```text
sleep_duration_hrs
exercise_day
stress_score
```

Other deployable fields are optional. Missing optional fields are passed as `NaN` and imputed by the trained preprocessing pipeline. The response reports missing input count, missing fields, and an input-quality level.

## Input quality

| Missing optional fields | Quality |
|---:|---|
| 0–3 | high |
| 4–8 | medium |
| >8 | low |

## Security and privacy notes

The Stage 8 prototype does not store requests, predictions, or user identifiers. It does not implement authentication. If deployed publicly, additional security controls should be added.

## Non-medical positioning

SleepFocus-AI is not a medical device and is not intended for diagnosis, treatment, or clinical decision-making. It is a research and educational prototype for machine learning benchmarking and explainability.

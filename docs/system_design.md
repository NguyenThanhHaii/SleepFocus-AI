# System Design

## Target architecture

```text
User Browser
    ↓
React Frontend
    ↓ HTTP /predict
FastAPI Backend
    ↓
Saved ML Model Artifact
```

## Backend responsibilities

- Load the final trained model.
- Validate input features.
- Run prediction.
- Return predicted score, performance band, and disclaimer.

## Frontend responsibilities

- Collect user inputs.
- Call backend prediction API.
- Display prediction result.
- Display non-medical disclaimer.
- Display XAI panel after Stage 7.

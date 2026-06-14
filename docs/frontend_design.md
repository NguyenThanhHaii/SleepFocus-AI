# SleepFocus-AI Frontend Design

## Purpose

The Stage 9 frontend is a React/Vite dashboard for the deployable SleepFocus-AI backend API. It is designed as an academic research prototype, not a consumer health product.

## Design Direction

- Vietnamese-first interface with English toggle.
- Left sidebar navigation.
- Clean research dashboard style.
- Light background, thin borders, restrained navy/slate/teal palette.
- No heavy gradients, no glassmorphism, no excessive rounded corners.
- Moderate typography weight to avoid an AI-generated SaaS look.

## Functional Sections

- Prediction form.
- Input guide.
- Result interpretation and reference suggestions.
- Deployable model information.
- Methodology.
- Limitations and ethics.
- API documentation shortcut.

## API Integration

The frontend calls:

- `GET /health`
- `GET /model-info`
- `POST /predict`
- `POST /explain`

The default API model must be `prototype_candidate / deployable_feature`.

## Input Policy

Required fields:

- `sleep_duration_hrs`
- `exercise_day`
- `stress_score`

Optional fields can be left blank. Missing values are handled by the backend preprocessing pipeline and reflected in `input_quality`, `missing_inputs`, and `warnings`.

The frontend must not ask for research-only or hard-to-collect inputs excluded from the deployable model.

## Result Interpretation

The result panel shows:

- Estimated cognitive performance score.
- Performance band.
- Typical model error.
- Estimated score range.
- Input quality.
- Warning messages.
- SHAP positive and negative influence factors.

The estimated score range is based on the model's average test error and is not a guaranteed confidence interval.

## Safety and Ethics

The UI includes a non-medical disclaimer. The prediction is for educational and research use only and should not be used for diagnosis, clinical decision-making, or replacing healthcare professionals.

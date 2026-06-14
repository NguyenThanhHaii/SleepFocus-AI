# SleepFocus-AI

**SleepFocus-AI** is an academic machine learning research prototype for estimating next-day cognitive performance from sleep and lifestyle-related inputs.

The project focuses on machine learning benchmarking, rule leakage analysis, explainable AI, backend API serving, frontend dashboard development, and local Docker deployment.

> **Safety notice:** SleepFocus-AI is not a medical device. It must not be used for diagnosis, clinical decision-making, or as a replacement for professional health advice.

---

## 1. Project Overview

SleepFocus-AI investigates whether supervised machine learning models can estimate a cognitive performance score from sleep, lifestyle, psychological, environmental, and health-context features.

The main academic objective is:

> To evaluate machine learning models for predicting cognitive performance from sleep and lifestyle data, while addressing model leakage, interpretability, and deployability.

The project is implemented as an end-to-end AI system:

```text
Raw dataset
→ Data audit and EDA
→ Feature role mapping
→ Data preparation pipeline
→ Model benchmarking
→ Rule leakage analysis
→ Error analysis
→ Explainable AI
→ FastAPI backend
→ React frontend
→ Docker Compose deployment
```

---

## 2. Research Problem

### Main task

This project is a **supervised machine learning regression task**.

### Target variable

```text
cognitive_performance_score
```

### Research question

```text
Can machine learning models estimate cognitive performance from sleep and lifestyle-related data in a way that is accurate, interpretable, and suitable for a deployable research prototype?
```

### Project boundaries

SleepFocus-AI does **not** aim to:

```text
- diagnose sleep disorders
- provide medical treatment recommendations
- replace doctors, psychologists, or sleep specialists
- make clinical or occupational decisions
```

The project focuses on:

```text
- model benchmarking
- data leakage analysis
- model explainability
- deployable prototype design
- responsible AI documentation
```

---

## 3. Dataset

The project uses a synthetic sleep health dataset:

```text
data/raw/sleep_health_dataset.csv
```

Dataset characteristics:

```text
Records: 100,000
Columns: 32
Main target: cognitive_performance_score
Task type: regression
Missing values: none in the original dataset
```

The dataset contains feature groups related to:

```text
- demographics
- sleep architecture
- lifestyle behavior
- psychological context
- health context
- environmental factors
- target variables
```

The original dataset includes three target-related columns:

```text
cognitive_performance_score
sleep_disorder_risk
felt_rested
```

Only `cognitive_performance_score` is used as the prediction target in this project.

---

## 4. Project Stages

The project is organized into eleven stages.

| Stage | Name                                     | Main Output                                        |
| ----- | ---------------------------------------- | -------------------------------------------------- |
| 0     | Project Setup                            | Project structure, environment, configuration      |
| 1     | Data Audit & EDA                         | Data quality report, data story, visualizations    |
| 2     | Feature Role Mapping & Experiment Design | Feature roles, scenario design, experiment config  |
| 3     | Data Preparation Pipeline                | Train/validation/test split, preprocessing bundle  |
| 4     | Modeling & Benchmark                     | Model comparison, best model, deployable model     |
| 5     | Rule Leakage Analysis                    | Leakage impact analysis and model role decision    |
| 6     | Error Analysis                           | Residuals, subgroup errors, prediction diagnostics |
| 7     | Explainable AI                           | SHAP global and local explanations                 |
| 8     | Backend API                              | FastAPI prediction and explanation API             |
| 9     | Frontend Dashboard                       | React research dashboard                           |
| 10    | Deployment                               | Docker Compose deployment                          |
| 11    | Final Documentation                      | README, report, slides, demo script                |

---

## 5. Feature Scenarios

Multiple feature scenarios were evaluated to understand performance, leakage risk, and deployment feasibility.

Key scenarios:

```text
full_feature
no_sleep_quality
deployable_feature
sleep_architecture_only
lifestyle_only
psychological_only
no_psychological_features
```

### Important model governance decision

The `full_feature` scenario achieved the best predictive performance, but it is **not used as the default deployed model** because it includes `sleep_quality_score`, which is treated as a high leakage-risk or rule-derived feature.

The deployed prototype uses:

```text
Scenario: deployable_feature
Model role: prototype_candidate
```

The deployable scenario excludes features that are not appropriate for direct user-facing prediction, including:

```text
sleep_quality_score
rem_percentage
deep_sleep_percentage
```

---

## 6. Modeling Summary

The project benchmarked multiple regression model families:

```text
DummyRegressor
Ridge
RandomForestRegressor
HistGradientBoostingRegressor
```

The primary evaluation metrics were:

```text
MAE
RMSE
R²
```

### Research benchmark model

The best research benchmark model used the `full_feature` scenario.

```text
Model family: HistGradientBoostingRegressor
Scenario: full_feature
Role: research_benchmark
Test MAE: 4.6244
Test RMSE: 5.8035
Test R²: 0.9319
```

This model is useful for research comparison, but it is not selected as the default deployed model.

### Deployable prototype model

The deployed model uses the `deployable_feature` scenario.

```text
Model family: HistGradientBoostingRegressor
Scenario: deployable_feature
Role: prototype_candidate
Test MAE: 6.8850
Test RMSE: 8.6429
Test R²: 0.8490
```

The deployable model has lower predictive performance than the research benchmark model, but it is more appropriate for a user-facing prototype because it avoids high leakage-risk and non-deployable features.

---

## 7. Rule Leakage Analysis

Rule leakage analysis showed that `sleep_quality_score` provides strong predictive signal and substantially improves benchmark performance.

However, because `sleep_quality_score` may encode rule-derived information closely related to the prediction target, using it in a deployed user-facing model would overstate practical model performance.

The final model governance decision is:

```text
Use full_feature model for research benchmarking.
Use deployable_feature model for backend and frontend deployment.
```

This decision prioritizes responsible model deployment over maximizing benchmark performance.

---

## 8. Error Analysis

Error analysis was conducted on the deployable model to understand prediction behavior in practical use.

The deployable model achieved:

```text
Test MAE: 6.8850
Test RMSE: 8.6429
Test R²: 0.8490
```

The frontend and backend expose the model's typical prediction error:

```text
Typical model error: ±6.89 points
```

The prediction response also includes an estimated score range based on average test error.

This range is not a statistical confidence interval. It is a practical uncertainty indicator based on observed test error.

---

## 9. Explainable AI

Explainable AI is implemented using SHAP.

The XAI stage provides:

```text
- global feature importance
- SHAP summary visualization
- SHAP dependence plots
- local explanation examples
- prediction-level explanation through the backend API
```

For the deployed model, SHAP explanations help identify which input factors increase or decrease an individual prediction.

Important interpretation note:

```text
SHAP values explain model behavior, not causal effects.
```

A feature with a positive SHAP contribution increases the model's predicted score for that specific input, but it does not prove that changing that feature will causally improve cognitive performance.

---

## 10. Backend API

The backend is implemented with FastAPI.

Backend location:

```text
app/backend/
```

Main endpoints:

| Endpoint      | Method | Purpose                             |
| ------------- | ------ | ----------------------------------- |
| `/health`     | GET    | Check backend status                |
| `/model-info` | GET    | Return model metadata               |
| `/predict`    | POST   | Predict cognitive performance score |
| `/explain`    | POST   | Return prediction explanation       |

The backend uses the deployable model artifact:

```text
models/final/deployable_model_bundle.joblib
```

### Minimal prediction payload

Only three fields are required:

```json
{
  "sleep_duration_hrs": 7.2,
  "exercise_day": 1,
  "stress_score": 4
}
```

Optional fields can improve input quality, but they are not required. Missing optional fields are handled by the preprocessing pipeline.

---

## 11. Frontend Dashboard

The frontend is implemented with React, Vite, and TypeScript.

Frontend location:

```text
app/frontend/
```

The dashboard provides:

```text
- Vietnamese-first UI
- English language toggle
- sidebar navigation
- prediction form
- automatic prediction explanation
- input guidance
- result interpretation
- limitation and ethics section
```

The frontend calls:

```text
POST /predict
POST /explain
GET /model-info
GET /health
```

The dashboard is designed as an academic research prototype, not a consumer medical product.

---

## 12. Deployment

The project supports Docker Compose local deployment.

Main deployment files:

```text
docker-compose.yml
app/backend/Dockerfile
app/frontend/Dockerfile
app/frontend/nginx.conf
docs/deployment_guide.md
scripts/validate_stage10.py
```

Run the full system:

```powershell
cd D:\project-ml-engineering\SleepFocus-AI
docker compose up --build
```

Local URLs:

```text
Frontend: http://localhost:8080
Backend:  http://localhost:8000
API docs: http://localhost:8000/docs
```

Stop services:

```powershell
docker compose down
```

---

## 13. Local Development

### Create and activate environment

```powershell
conda create -n sleepfocus-ai python=3.11 -y
conda activate sleepfocus-ai
pip install -r requirements.txt
```

### Run backend locally

```powershell
cd D:\project-ml-engineering\SleepFocus-AI
conda activate sleepfocus-ai
uvicorn app.backend.main:app --reload --host 127.0.0.1 --port 8000
```

### Run frontend locally

```powershell
cd D:\project-ml-engineering\SleepFocus-AI\app\frontend
npm install
npm run dev
```

Frontend development URL:

```text
http://localhost:5173
```

---

## 14. Validation

Run stage validators from the project root:

```powershell
python scripts\validate_stage1.py
python scripts\validate_stage2.py
python scripts\validate_stage3.py
python scripts\validate_stage4.py
python scripts\validate_stage5.py
python scripts\validate_stage6.py
python scripts\validate_stage7.py
python scripts\validate_stage8.py
python scripts\validate_stage9.py
python scripts\validate_stage10.py
```

Frontend production build:

```powershell
cd app\frontend
npm run build
```

Docker deployment validation:

```powershell
cd D:\project-ml-engineering\SleepFocus-AI
docker compose up --build
```

---

## 15. Repository Structure

```text
SleepFocus-AI/
├── app/
│   ├── backend/
│   └── frontend/
├── config/
├── data/
│   ├── raw/
│   └── processed/
├── docs/
├── models/
│   ├── experiments/
│   └── final/
├── notebooks/
├── reports/
│   ├── demo/
│   ├── figures/
│   ├── tables/
│   ├── drafts/
│   └── final/
├── scripts/
├── slides/
├── docker-compose.yml
├── requirements.txt
├── environment.yml
└── README.md
```

---

## 16. Limitations and Ethics

SleepFocus-AI has important limitations:

```text
- The dataset is synthetic.
- The model is not clinically validated.
- The system is not a medical device.
- Predictions include uncertainty and should be interpreted cautiously.
- SHAP explanations do not prove causal relationships.
- Some input variables may be sensitive or quasi-sensitive.
- The prototype should not be used for diagnosis, treatment, or high-stakes decisions.
```

The project is intended for academic evaluation and responsible AI demonstration.

---

## 17. Key Takeaways

The project demonstrates that:

```text
- machine learning can estimate cognitive performance from sleep and lifestyle features
- benchmark performance can be inflated by rule-derived or leakage-risk variables
- deployability requires more than selecting the highest scoring model
- SHAP improves transparency but does not establish causality
- a responsible AI prototype should expose uncertainty, limitations, and intended use boundaries
```

The final deployed system uses the `deployable_feature` model because it provides a better balance between predictive performance, interpretability, and practical deployment suitability.

---

# SleepFocus-AI Deployment Guide

## 1. Purpose

This document describes how to deploy and run the SleepFocus-AI research prototype using Docker Compose.

SleepFocus-AI is an academic machine learning prototype for estimating next-day cognitive performance from sleep and lifestyle inputs. The deployed system is intended for research and demonstration purposes only.

The system must not be used for medical diagnosis, clinical decision-making, or as a replacement for professional health advice.

---

## 2. Deployment Scope

The deployment includes two services:

| Service     | Technology           | Local URL             |
| ----------- | -------------------- | --------------------- |
| Backend API | FastAPI + Uvicorn    | http://localhost:8000 |
| Frontend UI | React + Vite + Nginx | http://localhost:8080 |

The backend serves the deployable model only.

---

## 3. Model Used in Deployment

The deployed backend uses the deployable model artifact:

```text
models/final/deployable_model_bundle.joblib
```

Associated metadata files:

```text
models/final/deployable_model_metadata.json
models/final/deployable_model_feature_names.json
```

Deployment model role:

```text
prototype_candidate
```

Deployment scenario:

```text
deployable_feature
```

This deployment does not use the research benchmark model:

```text
models/final/best_model_bundle.joblib
```

The research benchmark model achieved stronger predictive performance, but it is not used as the default deployed model because it depends on features that are not suitable for practical user-facing prediction, such as rule-derived or non-deployable sleep quality variables.

---

## 4. Prerequisites

Required software:

```text
Docker Desktop
Docker Compose
Git
```

For local non-Docker development:

```text
Python 3.11
Conda environment: sleepfocus-ai
Node.js
npm
```

---

## 5. Project Structure for Deployment

Relevant files:

```text
SleepFocus-AI/
├── docker-compose.yml
├── .dockerignore
├── app/
│   ├── backend/
│   │   ├── Dockerfile
│   │   └── main.py
│   └── frontend/
│       ├── Dockerfile
│       ├── nginx.conf
│       └── .env.example
├── models/
│   └── final/
│       ├── deployable_model_bundle.joblib
│       ├── deployable_model_metadata.json
│       └── deployable_model_feature_names.json
├── docs/
│   └── deployment_guide.md
└── scripts/
    └── validate_stage10.py
```

---

## 6. Run with Docker Compose

From the project root:

```powershell
cd D:\project-ml-engineering\SleepFocus-AI
docker compose up --build
```

After successful startup:

```text
Frontend: http://localhost:8080
Backend:  http://localhost:8000
API docs: http://localhost:8000/docs
```

---

## 7. Run in Detached Mode

To run the system in the background:

```powershell
docker compose up -d --build
```

To view logs:

```powershell
docker compose logs -f
```

To stop all services:

```powershell
docker compose down
```

---

## 8. Backend Health Check

Check backend status:

```powershell
Invoke-RestMethod http://localhost:8000/health
```

Check model information:

```powershell
Invoke-RestMethod http://localhost:8000/model-info
```

Expected result:

```text
The backend should return a healthy status and model metadata for the deployable model.
```

---

## 9. Prediction API Test

Minimal prediction request:

```powershell
$body = @{
  sleep_duration_hrs = 7.2
  exercise_day = 1
  stress_score = 4
} | ConvertTo-Json

Invoke-RestMethod `
  -Method Post `
  -Uri http://localhost:8000/predict `
  -ContentType "application/json" `
  -Body $body
```

The response should include:

```text
predicted_score
performance_band
estimated_error_mae
estimated_score_range
input_quality
warnings
model_role
scenario
```

---

## 10. Frontend Test

Open:

```text
http://localhost:8080
```

Manual checklist:

```text
[ ] Frontend page loads successfully
[ ] Sidebar navigation works
[ ] Input form is initially empty
[ ] Sample data button works
[ ] Clear input button works
[ ] Prediction request returns a result
[ ] Explanation panel is shown automatically
[ ] No CORS error appears in the browser console
[ ] Layout does not overflow
```

---

## 11. CORS Configuration

The backend must allow local frontend origins:

```text
http://localhost:5173
http://127.0.0.1:5173
http://localhost:8080
http://127.0.0.1:8080
```

Port `5173` is used for Vite development mode.

Port `8080` is used for Docker Compose frontend deployment.

---

## 12. Environment Variables

Frontend environment example:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

In Docker Compose, the frontend build should use:

```text
VITE_API_BASE_URL=http://localhost:8000
```

Backend environment example:

```text
APP_ENV=production
MODEL_ROLE=deployable
```

---

## 13. Validation

Run the Stage 10 validator from the project root:

```powershell
python scripts\validate_stage10.py
```

Expected output:

```text
[SleepFocus-AI] Stage 10 validation passed.
```

---

## 14. Common Issues

### 14.1 Frontend Docker build fails at `npm ci`

Cause:

```text
package.json and package-lock.json are not synchronized.
```

Fix:

```powershell
cd app\frontend
npm install
npm run build
```

Then rebuild Docker:

```powershell
cd D:\project-ml-engineering\SleepFocus-AI
docker compose up --build
```

### 14.2 CORS error in browser

Cause:

```text
The frontend origin is not allowed by the backend CORS configuration.
```

Fix:

```text
Add http://localhost:8080 and http://127.0.0.1:8080 to backend CORS origins.
```

### 14.3 Backend cannot find model files

Cause:

```text
Deployable model artifacts are missing from models/final.
```

Required files:

```text
models/final/deployable_model_bundle.joblib
models/final/deployable_model_metadata.json
models/final/deployable_model_feature_names.json
```

### 14.4 Port already in use

Check running containers:

```powershell
docker ps
```

Stop existing services:

```powershell
docker compose down
```

---

## 15. Deployment Notes

This deployment is intended for local demonstration and academic evaluation.

For production deployment, additional work would be required:

```text
- HTTPS configuration
- Authentication and access control
- Production logging
- Monitoring
- Model version registry
- Secure environment variable management
- Cloud or VPS deployment
- Domain and reverse proxy configuration
```

---

## 16. Ethical and Safety Notice

SleepFocus-AI is a research prototype. The prediction is an estimated cognitive performance score based on a machine learning model trained on synthetic data.

The output should be interpreted with caution. It is not a diagnosis, medical recommendation, or clinical decision support system.

The estimated score range is based on the model's average test error and is not a guaranteed confidence interval.

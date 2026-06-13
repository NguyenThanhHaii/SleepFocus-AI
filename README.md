# SleepFocus-AI

SleepFocus-AI is an AI & Data Science graduation project for predicting next-day cognitive performance from sleep, lifestyle, psychological, and health-context features.

## Research objective

Build, benchmark, audit, and explain machine learning regression models for `cognitive_performance_score`.

This project is **not** a medical diagnosis system and must not be used for clinical decision-making.

## Project stages

| Stage | Name | Main output |
|---:|---|---|
| 0 | Project Reset & Setup | Clean structure, config, environment, Git baseline |
| 1 | Data Audit & EDA | Data audit tables, EDA figures, key insights |
| 2 | Feature Role Mapping & Experiment Design | Feature role map, experiment matrix, leakage-risk list |
| 3 | Data Preparation Pipeline | Reusable preprocessing bundle |
| 4 | Modeling & Benchmark | Model comparison table, best model artifact |
| 5 | Rule Leakage Analysis | Ablation table and leakage discussion |
| 6 | Error Analysis | Residual and subgroup error analysis |
| 7 | XAI | SHAP-based global and local explanations |
| 8 | Backend API | FastAPI prediction service |
| 9 | React Frontend | User-facing prediction interface |
| 10 | Deployment | Docker/server deployment setup |
| 11 | Documentation, Report & Slides | Final report, slide deck, project docs |

## Recommended setup with Anaconda

```powershell
conda env create -f environment.yml
conda activate sleepfocus-ai
python -m ipykernel install --user --name sleepfocus-ai --display-name "Python (sleepfocus-ai)"
python scripts/validate_stage0.py
```

## VSCode workflow

1. Open this folder in VSCode.
2. Select interpreter: `conda env:sleepfocus-ai`.
3. Open notebooks from `notebooks/`.
4. Select kernel: `Python (sleepfocus-ai)`.
5. Run notebooks in stage order.

## Dataset location

Place the raw CSV here:

```text
data/raw/sleep_health_dataset.csv
```

## Git workflow

After each stage, run:

```powershell
git status
git add .
git commit -m "stage-0: initialize project structure"
```

Use one commit per completed stage.

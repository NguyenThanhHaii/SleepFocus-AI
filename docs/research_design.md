# Research Design

## Research question

How accurately can machine learning models predict `cognitive_performance_score` from sleep, lifestyle, psychological, and health-context features?

## Methodology

1. Audit and understand the dataset.
2. Map feature roles and leakage risks.
3. Build a reproducible preprocessing pipeline.
4. Benchmark multiple regression models.
5. Run ablation experiments for leakage analysis.
6. Analyze model errors by target range and subgroup.
7. Explain model behavior with XAI methods.
8. Convert the final model into an API-backed web application.

## Evaluation metrics

- MAE
- RMSE
- R²
- Median absolute error

## Risk controls

- Exclude all non-primary target columns from model inputs.
- Treat `sleep_quality_score` as a high-risk feature for ablation.
- Compare full-feature and deployable-feature settings.
- Include a non-medical disclaimer in the application.

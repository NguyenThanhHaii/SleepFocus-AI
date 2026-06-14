# SleepFocus-AI Model Card

## Intended use

SleepFocus-AI predicts `cognitive_performance_score` from sleep and lifestyle-related inputs for machine-learning research, explainability analysis, and prototype demonstration.

## Model roles

- `full_feature`: research benchmark and upper-bound performance reference; not the default deployment model.
- `no_sleep_quality`: leakage-reduced research comparison.
- `deployable_feature`: prototype candidate and recommended backend/frontend default model.

## Deployment default

- Scenario: `deployable_feature`
- Model role: `prototype_candidate`
- Model family: `boosting_tree_ensemble`
- Model name: `hist_gradient_boosting`
- Loss/objective: `squared_error / absolute_error`
- Selection rule: `Scenario models selected by lowest validation MAE; test set used only for final evaluation.`

## Test metrics

- MAE: 6.8850
- RMSE: 8.6429
- R²: 0.8490

## Explainability

SHAP was used to explain global and local model behavior. The top input features from the deployable explanation sample are:

- sleep_duration_hrs: mean |SHAP| = 10.6593
- mental_health_condition: mean |SHAP| = 7.4516
- exercise_day: mean |SHAP| = 5.5296
- stress_score: mean |SHAP| = 4.8073
- alcohol_units_before_bed: mean |SHAP| = 3.6825
- wake_episodes_per_night: mean |SHAP| = 2.6469
- room_temperature_celsius: mean |SHAP| = 1.0249
- sleep_latency_mins: mean |SHAP| = 1.0111

## Limitations and ethics

- The dataset is synthetic and should not be treated as clinical evidence.
- The model is not a medical diagnostic system and must not replace professional medical advice.
- Sensitive or quasi-sensitive attributes must not be used for discriminatory decision-making.
- XAI explanations describe model behavior, not causal effects.

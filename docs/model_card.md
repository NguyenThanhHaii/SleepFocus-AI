# SleepFocus-AI Model Card

## Intended use

This model predicts `cognitive_performance_score` from sleep, lifestyle, psychological, demographic, health-context, and environmental features. It is intended for machine-learning research, model benchmarking, explainability analysis, and prototype demonstration.

## Not intended use

The model is not a medical diagnostic system and must not be used as a substitute for professional medical advice.

## Final model

- Scenario: `full_feature`
- Model family: `boosting_tree_ensemble`
- Model name: `hist_gradient_boosting`
- Loss/objective: `squared_error / absolute_error`
- Selection rule: `Best model selected by lowest validation MAE. Test set used only for final evaluation.`

## Test metrics

- MAE: 4.6244
- RMSE: 5.8035
- R²: 0.9319

## Explainability

SHAP was used to explain global and local model behavior. The top input features from the explanation sample are:

- sleep_quality_score: mean |SHAP| = 10.4634
- sleep_duration_hrs: mean |SHAP| = 4.2898
- exercise_day: mean |SHAP| = 3.9883
- rem_percentage: mean |SHAP| = 3.0245
- mental_health_condition: mean |SHAP| = 2.9848
- deep_sleep_percentage: mean |SHAP| = 2.1616
- alcohol_units_before_bed: mean |SHAP| = 1.9055
- stress_score: mean |SHAP| = 1.8173

## Limitations

- The dataset is synthetic and should not be treated as clinical evidence.
- Stage 5 identified potential shortcut-learning concern around `sleep_quality_score`.
- XAI explanations describe model behavior, not causal effects.

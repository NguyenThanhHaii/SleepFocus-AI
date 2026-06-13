# Experiment Design

## Primary experiments

| Scenario | Purpose |
|---|---|
| `full_feature` | Estimate maximum predictive performance using all valid non-target features |
| `no_sleep_quality` | Test sensitivity to `sleep_quality_score` |
| `deployable_feature` | Test a practical input set for the future web app |
| `sleep_architecture_only` | Measure predictive power of sleep architecture variables |
| `lifestyle_only` | Measure predictive power of lifestyle variables |
| `psychological_only` | Measure predictive power of psychological variables |
| `no_psychological_features` | Test whether performance relies too strongly on stress/workload information |

## Model-selection rule

Select the best model by lowest validation MAE, then report final performance on the held-out test set.

## Leakage analysis rule

Compare each ablation scenario against `full_feature` using:

- delta MAE
- delta RMSE
- delta R²
- relative MAE increase percentage

# Limitations and Ethics

## Scope

SleepFocus-AI is an educational and research prototype for evaluating machine-learning models that predict cognitive performance from sleep and lifestyle data. It is not a medical product.

## Non-medical use

The system must not be used for medical diagnosis, clinical decision-making, mental-health assessment, or replacing healthcare professionals. Predictions should be interpreted as model outputs for research and demonstration only.

## Synthetic data limitation

The dataset is synthetic. Model performance can reflect the synthetic data-generation rules rather than real-world physiological or behavioral relationships. High benchmark performance should not be interpreted as real-world clinical validity.

## Feature leakage and shortcut-learning risk

The `full_feature` model achieves the strongest metrics but depends heavily on `sleep_quality_score`, which is treated as a composite/rule-derived feature. For this reason, `full_feature` is retained as a research benchmark rather than the default deployment model.

## Deployment model choice

The backend/frontend prototype should prefer the `deployable_feature` model artifact because it avoids `sleep_quality_score` and hard-to-collect sleep architecture inputs. This improves practical alignment, although it reduces predictive performance compared with the research benchmark.

## Sensitive and quasi-sensitive attributes

The data includes variables such as `mental_health_condition`, `gender`, and `country`. These features can encode sensitive or socially meaningful differences. They should not be used to make decisions that affect access to healthcare, employment, insurance, or other high-impact outcomes.

## Explainability limitation

SHAP explanations describe how the trained model uses input features. They do not prove causal relationships and should not be interpreted as medical or behavioral advice.

# Limitations and Ethics

## Dataset limitation

The dataset is synthetic. Results should be interpreted as evidence of machine-learning workflow quality, not clinical evidence.

## Medical limitation

SleepFocus-AI is not a medical diagnosis system. It must not be used to diagnose sleep disorders, mental-health conditions, or cognitive impairment.

## Leakage risk

Some synthetic features may encode rules used during data generation. `sleep_quality_score` is explicitly tracked as a possible leakage-risk feature and must be tested through ablation.

## Transparency requirement

The project includes XAI to make model behavior easier to inspect and communicate.

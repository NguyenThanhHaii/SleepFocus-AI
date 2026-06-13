# API Design

## Planned endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Check whether the backend is running |
| GET | `/model-info` | Return model metadata |
| POST | `/predict` | Predict cognitive performance score |
| POST | `/explain` | Return explanation for a prediction after XAI is implemented |

## Response rule

Every prediction response must include a disclaimer that this is an educational prototype, not a medical diagnosis.

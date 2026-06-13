# Configuration Overview

The file `config/project_config.yaml` stores shared project settings.

## Key sections

| Section | Purpose |
|---|---|
| `project` | Name, version, random seed, problem type |
| `runtime` | Conda environment and notebook kernel names |
| `paths` | Standard input/output folders |
| `targets` | Primary target and excluded targets |
| `columns` | Dataset column groups |
| `splitting` | Train/validation/test configuration |
| `modeling` | Metrics and model-selection rule |
| `risk_controls` | Leakage-risk and deployment-risk notes |

## Rule

Do not hard-code paths in notebooks. Load them from this configuration whenever possible.

# Sensitivity Analysis and Parameter Sweep Report

## Overview
A parameter sweep was conducted on the `SovereignGuardian` thresholds across 10 random seeds (0-9).

### Variables tested:
- **TUNER_QOL_TARGET**: 13, 15, 17
- **TUNER_ENV_LOW**: 10, 12, 14
- **TUNER_MCTS_POL_LIMIT**: 5, 8, 10

## Optimal Configuration
**TUNER_QOL_TARGET**: 17

**TUNER_ENV_LOW**: 10

**TUNER_MCTS_POL_LIMIT**: 5

**Average Survival Rounds**: 30.00

**Average Final Balance**: 13.94

## Detailed Results
| TUNER_QOL_TARGET | TUNER_ENV_LOW | TUNER_MCTS_POL_LIMIT | Avg Survival Rounds | Avg Final Balance |
| :--- | :--- | :--- | :--- | :--- |
| 17 | 10 | 5 | 30.00 | 13.94 |
| 17 | 12 | 5 | 30.00 | 13.94 |
| 17 | 10 | 8 | 30.00 | 11.82 |
| 17 | 12 | 8 | 30.00 | 11.82 |
| 17 | 10 | 10 | 30.00 | 10.30 |
| 17 | 12 | 10 | 30.00 | 10.30 |
| 13 | 10 | 5 | 30.00 | 8.48 |
| 13 | 10 | 8 | 30.00 | 8.48 |
| 13 | 10 | 10 | 30.00 | 8.48 |
| 13 | 12 | 5 | 30.00 | 8.48 |
| 13 | 12 | 8 | 30.00 | 8.48 |
| 13 | 12 | 10 | 30.00 | 8.48 |
| 13 | 14 | 5 | 30.00 | 8.48 |
| 13 | 14 | 8 | 30.00 | 8.48 |
| 13 | 14 | 10 | 30.00 | 8.48 |
| 15 | 10 | 5 | 30.00 | 8.48 |
| 15 | 10 | 8 | 30.00 | 8.48 |
| 15 | 10 | 10 | 30.00 | 8.48 |
| 15 | 12 | 5 | 30.00 | 8.48 |
| 15 | 12 | 8 | 30.00 | 8.48 |
| 15 | 12 | 10 | 30.00 | 8.48 |
| 15 | 14 | 5 | 30.00 | 8.48 |
| 15 | 14 | 8 | 30.00 | 8.48 |
| 15 | 14 | 10 | 30.00 | 8.48 |
| 17 | 14 | 5 | 30.00 | 8.48 |
| 17 | 14 | 8 | 30.00 | 8.48 |
| 17 | 14 | 10 | 30.00 | 8.48 |

# Stamp contrasts after byte storage

The [protocol](OffsetCodesPlan.md) rounds each branch before subtraction. Categories are mutually exclusive. The dry subgroup starts dry without the stamp. The wet subgroup starts wet in both branches.

## Primary evaluation

| Order | Material | Sites | Roughness only | Normal only | Both | Neither |
|---|---|---|---:|---:|---:|---:|
| stamp first | neural | all 73 | 17 | 10 | 37 | 9 |
| stamp first | neural | dry 30 | 1 | 5 | 21 | 3 |
| stamp first | neural | wet 43 | 16 | 5 | 16 | 6 |
| stamp first | analytic | all 73 | 16 | 8 | 42 | 7 |
| stamp first | analytic | dry 30 | 0 | 4 | 22 | 4 |
| stamp first | analytic | wet 43 | 16 | 4 | 20 | 3 |
| stamp first | linear | all 73 | 36 | 0 | 0 | 37 |
| stamp first | linear | dry 30 | 17 | 0 | 0 | 13 |
| stamp first | linear | wet 43 | 19 | 0 | 0 | 24 |
| wash first | neural | all 73 | 16 | 8 | 41 | 8 |
| wash first | neural | dry 30 | 2 | 5 | 21 | 2 |
| wash first | neural | wet 43 | 14 | 3 | 20 | 6 |
| wash first | analytic | all 73 | 15 | 9 | 43 | 6 |
| wash first | analytic | dry 30 | 2 | 4 | 22 | 2 |
| wash first | analytic | wet 43 | 13 | 5 | 21 | 4 |
| wash first | linear | all 73 | 19 | 0 | 0 | 54 |
| wash first | linear | dry 30 | 0 | 0 | 0 | 30 |
| wash first | linear | wet 43 | 19 | 0 | 0 | 24 |

The neural comparison met the joint majority criterion across both orders.

Maximum absolute changes in code units follow.

| Order | Material | Normal x | Normal y | Normal z | Roughness |
|---|---|---:|---:|---:|---:|
| stamp first | neural | 1 | 1 | 1 | 4 |
| stamp first | analytic | 2 | 1 | 1 | 3 |
| stamp first | linear | 0 | 0 | 0 | 1 |
| wash first | neural | 1 | 1 | 1 | 4 |
| wash first | analytic | 2 | 1 | 1 | 4 |
| wash first | linear | 0 | 0 | 0 | 1 |

## Agreement checks

Each comparison covers 3,536 component bytes. The last two columns compare 884 linear roughness bytes against exact rational evaluation.

| Order | Material | Evaluator disagreements | Primary vs rational | Independent vs rational |
|---|---|---:|---:|---:|
| stamp first | neural | 0 | — | — |
| stamp first | analytic | 0 | — | — |
| stamp first | linear | 0 | 13 | 13 |
| wash first | neural | 0 | — | — |
| wash first | analytic | 0 | — | — |
| wash first | linear | 0 | 30 | 30 |

The linear control can change by one code through rounding alone. The comparison does not measure visibility. Run `python contact/offset_codes_score.py`.

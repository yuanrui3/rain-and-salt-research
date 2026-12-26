# Compatibility with one offset across histories

Each column shows the compatible amount divided by the total for that subset. The energy column uses sums of squared byte contrast drift. The last two columns describe pair 30. See the [protocol](CompatibilityPlan.md).

| Weight | Direction | All pairs | Any change | Nonzero drift | Energy | Compatible 30 | Energy 30 |
|---|---|---:|---:|---:|---:|---|---:|
| main | forward | 163/164 | 37/38 | 22/23 | 22/23 | yes | 1 |
| main | reverse | 163/164 | 37/38 | 22/23 | 22/23 | yes | 1 |
| both | forward | 162/164 | 46/48 | 32/34 | 32/34 | no | 1 |
| both | reverse | 162/164 | 46/48 | 32/34 | 32/34 | yes | 1 |

The forward strict majority criterion at the higher weight was met. Compatibility only shows that some offset could produce both target codes. The two simulated continuous shifts could still differ.

Run `python scope/compatibility_score.py` from the repository root.

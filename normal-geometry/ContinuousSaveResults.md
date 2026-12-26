# Initial heat intervals with a changed observation

The [protocol](ContinuousSavePlan.md) assigns uniform length to the initial heat interval [0,1]. Earlier and later refer to predicted first coverage relative to the full-state ten-second observations. The last column uses continuous crossing time.

| Interval (s) | Policy | Earlier | Later | Changed | Max shift (ticks) | Supremum error (s) |
|---:|---|---:|---:|---:|---:|---:|
| 10 | Once | 0.001252411 | 0.001234714 | 0.002487126 | 1 | 0.064494137 |
| 10 | Repeat | 0.000435143 | 0.014517829 | 0.014952972 | 1 | 0.690195971 |
| 10 | Clock | 0.003589717 | 0.000000000 | 0.003589717 | 1 | 0.050000000 |
| 60 | Once | 0.001252411 | 0.001234714 | 0.002487126 | 1 | 0.064494137 |
| 60 | Repeat | 0.005868952 | 0.008348659 | 0.014217611 | 1 | 0.809841988 |
| 60 | Clock | 0.003589717 | 0.000000000 | 0.003589717 | 1 | 0.050000000 |
| 600 | Once | 0.001252411 | 0.001234714 | 0.002487126 | 1 | 0.064494137 |
| 600 | Repeat | 0.003138892 | 0.002502370 | 0.005641262 | 1 | 0.314239830 |
| 600 | Clock | 0.003589717 | 0.000000000 | 0.003589717 | 1 | 0.050000000 |

At ten seconds, Repeat minus Once is +1.246584589 percentage points. The continuous interval removes the special alignment of the [original grid](RepeatSaveResults.md) with heat midpoints. Clock assumes known constant cooling. These lengths do not estimate frequencies in weather or gameplay. Run `python normal-geometry/continuous_save.py`.

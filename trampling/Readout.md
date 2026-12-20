# The useful reference changed from one point to another

**A half-frost standard increased the guaranteed separation of two roughness readings at one of 16 points.** At two other points only the full-frost standard helped. The two responses were a fixed synthetic ice function and a network trained to approximate it. The [protocol](ReadoutPlan.md) was [published before scoring](https://github.com/yuanrui3/rain-and-salt-research/commit/84e1dc82cce7370cb5c1cc4bc736d9a28f19c647). [All 64 rows](readout.txt) include ties and both geometries.

The two frost patterns have the same mean. One mixes 1 and 1/2, the other 59/62 and 55/62, both with weights 8/9 and 1/9. We evaluate locally before averaging. In the main test both contributions use the same surface coordinate. The spatial control moves only the second by 1/64 in u. Both patterns and all standards share this change.

## What a second reading can buy

An observer tries to identify the pattern without knowing which material produced the reading. Every component can have an arbitrary error up to a common bound. Half the smallest maximum-component distance between competing explanations is the first bound at which ambiguity is possible.

Let M be the minimum distance if both explanations use the same material and U the minimum allowing different materials. Within each explanation a standard must use the same material as the target. If its two possible readings differ by c, then the joint distance is

    J = min(M, max(U, c)).

Both same-material comparisons are unchanged. The two cross-material comparisons each take the maximum of their target distance and the same c. Hence a reference helps only where U < M and c > U. This identity uses just two candidate responses. The zero-frost responses coincide, so J(0) equalled U throughout.

### Count of points out of 16

“Restored” counts only cases where the half-frost standard brought a strict shortfall back to M. The last three columns compare full frost with half frost.

| Geometry and channel | U below M | Half helped | Restored | Full higher | Tied | Full lower |
|---|---:|---:|---:|---:|---:|---:|
| Same, roughness | 8 | 1 | 1 | 2 | 13 | 1 |
| Same, normal | 4 | 1 | 0 | 1 | 15 | 0 |
| Shifted, roughness | 10 | 5 | 1 | 5 | 9 | 2 |
| Shifted, normal | 8 | 2 | 0 | 4 | 12 | 0 |

### Median error threshold, multiplied by 100,000

Each entry is the median of 16 half-distances. Normal components are averaged without renormalizing. Their errors are component differences, not angles.

| Geometry and channel | Matched | Target only | Zero | Half | Full |
|---|---:|---:|---:|---:|---:|
| Same, roughness | 8.756 | 8.005 | 8.005 | 8.756 | 8.005 |
| Same, normal | 8.642 | 8.642 | 8.642 | 8.642 | 8.642 |
| Shifted, roughness | 44.032 | 12.151 | 12.151 | 12.151 | 37.882 |
| Shifted, normal | 38.745 | 30.258 | 30.258 | 32.630 | 38.458 |

A median can hide how localized the gain was. In the first row the single improvement at (0.375, 0.125) brought the median up to the matched median. Seven other shortfalls remained. Conversely, five shifted roughness improvements left their median unchanged.

The full standard wins at (0.625, 0.625) on same-coordinate roughness, while the half standard wins at (0.375, 0.125). This rules out carrying over the [quadratic family's optimum](Calibration.md) to every point here. The two materials need not agree at full frost. The experiment does not rank untested standards or establish appearance differences in a rendered scene. These are constructed inputs on one training phase. They do not represent actual frozen trails.

## Verification

From the repository root run these commands.

```
python -B trampling/test_readout.py
python -B trampling/report_readout.py
python -B trampling/check_readout.py
```

The [distance calculation](readout.py) checked observation boxes at the limiting radius and just below it where possible. It also checked explicit nine-sample averages, the pooled-input tie and the base-material tie. [Tests](test_readout.py) include 1,024 integer cases, vector and spatial controls and five corrupted reports. An [independent scalar implementation](check_readout.py) uses the same weights and phase generator, reconstructs both responses without calling the material evaluator and checks all 64 [reported](report_readout.py) rows, 20 medians and 24 counts.

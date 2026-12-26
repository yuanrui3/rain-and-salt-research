# One uniform heat save over the full initial domain

The [protocol](Plan.md) partitions initial heat into 140,579 intervals. Lengths weight heat uniformly. Each mismatch counts one timestamp among 721.

| Mismatches | Raw length | Grouped length |
|---:|---:|---:|
| 0 | 0.640025325273 | 0.663655589350 |
| 1 | 0.240420461857 | 0.229415680806 |
| 2 | 0.082229782466 | 0.077899494032 |
| 3 | 0.029144851330 | 0.022959327616 |
| 4 | 0.007047365092 | 0.005293030837 |
| 5 | 0.000968905801 | 0.000640745601 |
| 6 | 0.000126429733 | 0.000099253311 |
| 7 | 0.000034682782 | 0.000034682782 |
| 8 | 0.000002195666 | 0.000002195666 |

| Trace | Mean | Any change | Maximum | First heat interval |
|---|---:|---:|---:|---|
| Raw | 0.526367493350 | 0.359974674727 | 8 | [0.003027825049, 0.003028588062] |
| Grouped | 0.479324367737 | 0.336344410650 | 8 | [0.003027825049, 0.003028588062] |

The grouped maximum exceeds the [forecast-specific optimum of one](../normal-geometry/RadiusResults.md).

| Channel | Largest error | First heat interval | Time (s) | Site (zero-based) |
|---|---:|---|---:|---:|
| Normal chord | 0.000509919247 | (0.001454653176, 0.001458660243) | 7140 | 14 |
| Roughness | 0.002148342493 | (0.001454653176, 0.001458660243) | 7140 | 1 |

Brackets show endpoint ownership before rounding. The experiment uses one synthetic forecast and measures numerical differences. It does not measure visibility or gameplay frequency. Run `python heat-replay/score_heat.py`.

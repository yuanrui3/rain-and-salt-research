# Identical shading records and delayed ice formation

The [construction](RestartPlan.md) starts both histories at zero heat. Mild and strong denote one hour each at 3 and 8 °C. The reset control discards both warm hours at the save. All event times are seconds after saving.

## Continuous solver

| History | Heat (mm equivalent) | Rime | Coverage | Thickness | Frost 8 | Frost 16 |
|---|---:|---:|---:|---:|---:|---:|
| Mild then strong | 0.753963077 | 0.000000000 | 0 | 0 | 0 | 0 |
| Strong then mild | 0.578691525 | 0.000000000 | 0 | 0 | 0 | 0 |
| Reset | 0.000000000 | 0.000000000 | 0 | 0 | 0 | 0 |

| History | Zero heat | Coverage threshold |
|---|---:|---:|
| Mild then strong | 3585.656058330 | 3773.791901886 |
| Strong then mild | 2869.913103910 | 3058.048947466 |
| Reset | 0.000000000 | 188.135843556 |

| History | First ice | First coverage byte | First mask | Reset error ice | Reset error byte | Reset error mask |
|---|---:|---:|---:|---:|---:|---:|
| Mild then strong | 3590 | 3780 | 4480 | -3580 | -3590 | -3580 |
| Strong then mild | 2870 | 3060 | 3770 | -2860 | -2870 | -2870 |
| Reset | 10 | 190 | 900 | 0 | 0 | 0 |

Coverage bytes differed at 415 of 721 observations.
The first history crossed 720 seconds later than the second. The worst absolute timing error for a common prediction is at least 360 seconds. The separation test passed.

## Ten-second solver

| History | Heat (mm equivalent) | Rime | Coverage | Thickness | Frost 8 | Frost 16 |
|---|---:|---:|---:|---:|---:|---:|
| Mild then strong | 0.753643400 | 0.000000000 | 0 | 0 | 0 | 0 |
| Strong then mild | 0.578529480 | 0.000000000 | 0 | 0 | 0 | 0 |
| Reset | 0.000000000 | 0.000000000 | 0 | 0 | 0 | 0 |

| History | First ice | First coverage byte | First mask | Reset error ice | Reset error byte | Reset error mask |
|---|---:|---:|---:|---:|---:|---:|
| Mild then strong | 3590 | 3780 | 4480 | -3580 | -3590 | -3580 |
| Strong then mild | 2880 | 3060 | 3770 | -2870 | -2870 | -2870 |
| Reset | 10 | 190 | 900 | 0 | 0 | 0 |

Coverage bytes differed at 415 of 721 observations.
The first history crossed 720 seconds later than the second. The worst absolute timing error for a common prediction is at least 360 seconds. The separation test passed.

The source byte and the final coverage mask have separate thresholds. Neither establishes visibility. This synthetic model does not predict natural ice.

Run `python normal-geometry/restart_score.py`.

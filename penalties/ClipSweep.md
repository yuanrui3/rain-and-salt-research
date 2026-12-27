# Continuous exposure search did not improve the best shared setting

One ring and one gain had to serve **all 384 synthetic frost cases**. Maximizing the weakest local response selected the 15° ring at gain 64. This setting already belonged to the [six-point grid](PanelClip.md). Searching continuously from 1/16 to 64 gave the same score of 3.80836, an improvement factor of 1.00000. The gain reached the search ceiling. This result says nothing about gains above it.

| Ring | Distinct clipping thresholds | Intervals checked | Best gain or limit | Worst-case score or limit |
|---|---:|---:|---:|---:|
| 5° | 3,072 | 975 | 1.090880 from below | 3.315397 |
| 15° | 0 | 1 | 64 | 3.808364 |
| 30° | 0 | 1 | 64 | 0.127023 |
| 60° | 0 | 1 | 64 | 0.004275 |

For the 5° ring, taking gain 1.090753 inside the best interval gave 3.315011. The closest reading was about 0.000116 from the ceiling. We do not assign a derivative at that ceiling. For the other three rings the best setting was attained. None of the maxima tied within 10⁻⁹.

## Why no intermediate gain wins

For each material state, a light with linear signal S clips as gain crosses 1/S. Between consecutive thresholds the derivative rows that survive stay fixed apart from the common gain. The minimum singular value, including the normalization by √8, therefore scales linearly with gain. The minimum across cases scales in the same way. Only the upper end of each interval can give its supremum.

The [sweep](clip_sweep.py) grouped thresholds by exact reciprocals of the computed floating-point signals and updated only affected cases. We recomputed all scores at every interval midpoint. Once a single case retained fewer than three rows, its minimum sensitivity was zero for the rest of the range. This allowed early termination for 5°. A [separate check](test_clip_sweep.py) used hand derivatives with independently evaluated masks for each original gain and one feasible gain per winning interval.

[Plan](ClipSweepPlan.md) · [Full output](clip-sweep.txt). Run `python -B penalties/test_clip_sweep.py`. Limiting cases list material, frost code, phase and zero-based site. In the winning design it was analytic code 33, phase 0, site 14.

This comparison assumes a deterministic ceiling and equal additive noise after readout. It maximizes a local score over the same repeated synthetic states used to choose the setting. It does not establish an optimal exposure for a real camera.

[Transferring the selected setting](ClipTransfer.md) to the weather comparison reverses one ranking.

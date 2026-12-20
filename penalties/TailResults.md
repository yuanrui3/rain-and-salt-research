# A smaller pooled drift can hide a larger worst case

**Increasing the interaction weight reduced the pooled thickness drift but raised its maximum.** When we averaged the worst two through eight storms for each fit, the roughness comparison with eight-bit frost also reversed. Three other comparisons resisted every nondecreasing convex loss on the storm magnitudes.

[Design published before this breakdown](https://github.com/yuanrui3/rain-and-salt-research/blob/186dfbbea8b3afd1ae82e1109afdd247843ba847/penalties/Tails.md) · [All 820 gaps and witnesses](tail_scores.txt) · [Original pooled comparison](README.md)

For each of 164 previously inspected synthetic pairs, we measured how moving a solver update changed the wet-first minus dry-first response. We first took the RMS over registered sites within a pair. We then asked how much the result depends on the way we aggregate those magnitudes across pairs.

![The worst thickness case rises. Eight-bit roughness falls for k from two to eight. Both continuous material channels rise throughout.](tails.svg)

## Mean versus maximum

Every number below is higher weight minus lower weight, multiplied by one million. Thickness is in mm before scaling. Roughness and normal vector changes use their own units. Positive means more drift. Each fit contributes its own k largest magnitudes, which can belong to different storms.

| Field | Pooled RMS | Maximum | Arithmetic mean |
|---|---:|---:|---:|
| Thickness | -100.792 | +80.351 | -38.900 |
| Roughness, byte | +109.310 | +0.000 | +93.090 |
| Normal, byte | +18.405 | +0.000 | +15.090 |
| Roughness, continuous | +10.369 | +215.834 | +2.781 |
| Normal, continuous | +1.846 | +45.048 | +0.653 |

Replacing pooled RMS with the arithmetic mean reversed none of the five comparisons. The single largest drift tied in both eight-bit channels. The next table gives extreme differences in the same scaled units, with k in parentheses. Counts are positive / negative / exact zero / other gaps within 1e−9 in the original units.

| Field | Minimum (k) | Maximum (k) | Counts |
|---|---:|---:|---:|
| Thickness | -373.086 (14) | +80.351 (1) | 1 / 163 / 0 / 0 |
| Roughness, byte | -45.932 (2) | +414.659 (33) | 156 / 7 / 1 / 0 |
| Normal, byte | +0.000 (1) | +63.044 (33) | 163 / 0 / 1 / 0 |
| Roughness, continuous | +2.781 (164) | +215.834 (1) | 164 / 0 / 0 / 0 |
| Normal, continuous | +0.653 (164) | +45.048 (1) | 164 / 0 / 0 / 0 |

## Two explicit reversals

Charge only the amount by which a pair's drift exceeds a threshold, then average over all 164 pairs. This is a nondecreasing convex loss. The [predeclared rule](Tails.md) gives thresholds that demonstrate a reversal of the pooled ranking.

* For thickness, the higher weight increases mean excess above 0.005523655 mm by approximately 4.89948 × 10⁻⁷ mm. Only k = 1 opposes the pooled direction.
* For eight-bit roughness, the higher weight decreases mean excess above 0.001941260 by approximately 5.60152 × 10⁻⁷. The largest opposite gap is at k = 2. The direction stays opposite through k = 8, then agrees with pooled RMS.

Thresholds are rounded here. They illustrate a mathematical sensitivity and carry no perceptual interpretation. With eight-bit normals and both continuous channels, the higher weight never lowers any upper sum. The [weak majorization argument](Tails.md) therefore rules out a lower average loss for the higher weight for every nondecreasing convex loss on these fixed magnitudes. Some losses can tie.

This result holds for the **same storm set**. [Omitting one particular storm](Concentration.md) can still reverse both continuous results. Changing the loss and changing the sample answer different questions. No claims follow about forecast accuracy or new weather.

## Verification

For a quick check without fitting a model, run `python -B penalties/archive.py` from the repository root. The [pooled and omitted scores](Archive.md) suffice to confirm all 818 nonzero directions under the stated RMS tolerance. The two tied maxima require the original magnitudes.

From the repository root run `python -B penalties/tail_report.py`. The [replay](tail_report.py) checks all pooled and fixed-fit omission scores against the archived deletion file and checks the original pair counts. Run `python -B penalties/verify_tails.py`. The [independent calculation](verify_tails.py) recovers each largest-k sum by minimizing excess plus k times the threshold, using exact integer representations of the binary magnitudes. It checks the witnesses on unsorted values. The zero decisions refer to these stored numerical inputs.

Run `python -B penalties/test_tail_report.py` for invented controls, `python -B penalties/test_tail_claims.py` for both tables and `python -B penalties/plot_tails.py` for the diagram. In the full report, channel rows give the pooled gap and counts, tail rows give k and its mean gap, and witness rows identify the worse fit, k, threshold, signed mean excess gap and sign of the corresponding tail comparison.

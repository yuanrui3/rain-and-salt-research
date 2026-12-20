# Matching the measurement area still reversed the ranking after lighting

**All four light-group comparisons switched from the neural material to the fitted table** when we averaged the predictions over the same 5 mm square as the reference. We shaded each site first, then averaged the resulting light signal. The [earlier reversal](Results.md) had concerned measurements of the material itself.

The stronger effect was the size of the error. For **both** methods in every group, comparing point predictions with the averaged reference gave roughly **493 to 1,694 times** the mean squared error obtained with matched averaging. A small advantage over another model can therefore accompany a large error shared by both.

[Design published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/842d3d27f2d918a214bd5463be96df4ce6baf0b2/area-average/Lighting.md) · [All lamps, scores and controls](lit.txt)

![Matched prediction and reference areas lower the errors of both methods across all four probe groups.](lit.svg)

## What the light probes measured

At 8 and 12 seconds we subtracted the unstamped image from the stamped image. We measured how accurately each model reproduced that signed change at 165 sites with an overhead view. Each row averages squared errors equally over eight planar lamps or four lamps outside that plane. The four rows describe two times on the same synthetic film.

The table gives neural error minus table error in units of 10⁻⁶ squared signal. Negative values favour the network. “Point” samples both images at the centre. “Reference only” averages just the target over a 5 mm square. “Matched” averages both, and “Prediction only” averages just the predictions.

| Time | Lamps | Point | Reference only | Matched | Prediction only |
|---|---|---:|---:|---:|---:|
| 8 s | Planar | +0.17347 | −0.59383 | +0.10372 | +0.65247 |
| 8 s | Off-plane | +0.14688 | −0.60801 | +0.07994 | +0.57493 |
| 12 s | Planar | +0.03759 | −1.26296 | +0.02107 | +0.97234 |
| 12 s | Off-plane | +0.04841 | −0.48020 | +0.02764 | +0.43486 |

At 8 seconds under planar lamps, for example, the mismatched errors were 9.69 × 10⁻⁵ for the network and 9.75 × 10⁻⁵ for the table. Matching the area reduced them to 1.91 × 10⁻⁷ and 8.71 × 10⁻⁸ respectively. Omitting the stamp gave 8.86 × 10⁻³ in both comparisons.

## Which results depend on the light?

All four primary comparisons reversed in the specified direction, with zero ties, opposite reversals or unchanged rankings. Across individual lamp and time pairs, **19 of 24** reversed, two stayed with the network and three stayed with the table. None reversed in the opposite direction or tied. The table won 23 of 24 point comparisons and 21 of 24 prediction-only comparisons.

Removing lamp 10 (38°, −90°) changed both asymmetric rankings in the 8-second off-plane group. With only the reference averaged, the gap changed from −0.60801 to +0.33550 in the table's units. With only predictions averaged, it changed from +0.57493 to −0.14224. No other single removal changed a group winner. We kept all lamps for scoring.

## Why the gap moved

For each method let e be the point prediction error against the averaged target and b the change in prediction from averaging. The loss changes by the sum of the mean of 2eb and the mean of b². Here are the neural minus table differences of those terms in the same units.

| Time | Lamps | Cross term | Squared change | Sum |
|---|---|---:|---:|---:|
| 8 s | Planar | +0.90527 | −0.20772 | +0.69755 |
| 8 s | Off-plane | +0.93554 | −0.24759 | +0.68796 |
| 12 s | Planar | +1.63074 | −0.34670 | +1.28404 |
| 12 s | Off-plane | +0.62569 | −0.11785 | +0.50783 |

The network's prediction moved less in mean square. The table's change was more effective at cancelling its original error. The cross term dominated in every row. The sum is computed before rounding.

## Checks and limits

Both materials beat omission for every active lamp and setting. All errors were zero before stamping, after washout and after record eviction. No light or half-vector dot product was negative or zero. Independent scalar lighting and spatial integration agreed within 10⁻¹². The factored and direct gaps and the loss decompositions agreed within 10⁻¹⁴. We recovered the preceding material measurements exactly.

This is a synthetic light-response test with the same assumed material target as the earlier experiment. It does not measure visibility, camera realism or performance on fresh surfaces. The probes share the same film, geometry and view. The individual lamp counts are descriptive.

Run `python -B area-average/test_signal_controls.py`, then `python -B area-average/test_lit.py` and `python -B area-average/lit.py` from the repository root. Compare the [output](lit.txt) with the replay. The first three lines describe the record formats. Lamp numbers follow the order in the design. Run `python -B area-average/verify_lit.py` and `python -B area-average/test_lit_report.py` to reconstruct group comparisons and test altered records. Generate the chart with `python -B area-average/lit_figure.py`. A [separate design](StormLighting.md) tests the light response when a solver changes its update time.

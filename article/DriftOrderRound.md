# Does the rounding rule matter for the trained readout?

[Plan](DriftOrderRoundPlan.md) · [Integer results](drift-order-round.txt) · [Solver](drift_order_round.py) · [Exhaustive check](test_drift_order_round.py)

[Nearest storage](DriftOrderPairs.md) preserved the pooled ranking on the inspected pairs. We asked whether this follows from using adjacent binary16 levels alone. At each site and for each input key and scalar output, allow either enclosing level. Exactly representable values stay fixed. Repeated inputs must reuse the same decision. No normal is renormalized here.

The measure is the mean squared drift for both minus that for main over 164 pairs and 16 registered sites. We sum components within each normal. Positive values mean greater drift for the joint arm. This difference of squares has the same sign as the difference of pooled RMS values but a different magnitude.

| Output | Minimum | Nearest even | Maximum | Free choices | Pair couplings |
| --- | ---: | ---: | ---: | ---: | ---: |
| Roughness | 6.818673e-08 | 1.551461e-07 | 2.469055e-07 | 3040 | 1424 |
| Raw normal | -4.302098e-08 | 4.328018e-09 | 6.906529e-08 | 8962 | 4272 |

Every permitted table kept roughness positive at all 16 sites. Either sign was attainable at each site for raw normals. The pooled extremes are attainable because choices can differ between sites and components. These extrema deliberately permit selection using the entire comparison. A [single shared rounding rule](DriftOrderCut.md) gives a much narrower range.

## Verification

Use integers in units of 2⁻²⁴, including subnormals. Expand the squared four-cell contrasts into factors on single keys and key pairs, retaining the closed key. There are 190 keys before cancellation. For each site and scalar component, eliminate a binary choice by collecting its factors and minimizing or maximizing over its two levels for every assignment of the remaining neighbors. Record the chosen level and recover the full table in reverse. At most three neighbors remained at any elimination. Replay every optimum through the original cell differences.

The independent check rebuilds the matrix from schedule changes and finds 18 disconnected components after signed cancellation. The largest contains 13 keys. Enumerating all choices in each component verifies the extrema. Signed integers in the result file share denominator 738590338888761344, equal to 164 × 16 × 2⁴⁸. The two controls always round down or always round up.

These are possibilities for the archived synthetic comparison. No alternate table was deployed or evaluated for visible fidelity.

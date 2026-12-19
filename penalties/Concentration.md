# The pooled tradeoff occurred in a minority of pairs

Increasing the interaction weight reduced thickness drift and raised both shading drifts in **12 of 164 pairs with eight-bit frost** and **26 of 164 with continuous frost**. The three pooled changes survived every individual pair omission with eight-bit frost. With continuous frost, omitting one pair reversed both shading changes.

[Retrospective design](Influence.md) · [Full scores and joint counts](influence.txt) · [Original comparison](README.md) · [Rounding study](Precision.md)

## Which changes happened together?

The unit is a previously inspected synthetic weather pair. A lower drift means that the signed effect of weather order changes less when the solver updates at a different time. It says nothing by itself about the accuracy of that effect. We compare the higher interaction weight with the lower weight at each pair. A difference in root mean square (RMS) drift within 10⁻⁹ of zero counts as a tie. Each material uses the same reference coverage and 16 sites, including closed gates.

![Among 67 pairs with lower thickness drift, both material drifts tied in 47 with eight-bit frost and eight with continuous frost.](paired.svg)

Thickness drift fell in 67 pairs, tied in 53 and rose in 44. Of those 67 decreases, both continuous material drifts fell in 28 and rose in 26. The pooled result can therefore coexist with more examples of all three drifts falling than examples of thickness drift falling while both material drifts rise. Squaring the drift before averaging lets a few large values outweigh many small ones.

## Concentration of the squared changes

For each channel, subtract the lower-weight mean squared drift from the higher-weight value within each pair. Rank pairs by the absolute value of that difference. The last two columns give shares of the sum of absolute differences, before increases and decreases cancel. Rankings may differ by channel. The three count columns use RMS drift and include all 164 pairs.

| Channel | Lower | Tied | Higher | Largest share | Top five share |
|---|---:|---:|---:|---:|---:|
| Thickness | 67 | 53 | 44 | 11.2% | 46.1% |
| Roughness, eight bits | 10 | 136 | 18 | 5.2% | 24.8% |
| Normal, eight bits | 8 | 136 | 20 | 4.7% | 23.5% |
| Roughness, continuous | 48 | 67 | 49 | 29.3% | 63.0% |
| Normal, continuous | 46 | 69 | 49 | 31.8% | 65.6% |

## What happens if we omit observations from scoring?

The table gives the direction of the change in RMS drift. Columns 0–3 refer to the original folds. “Within” scores only that fold. “Without” scores its complement with every prediction fixed. Arrows mean higher or lower with the larger interaction weight.

| Channel | Pooled | Within 0, 1, 2, 3 | Without 0, 1, 2, 3 | Single omissions reversing the result |
|---|:---:|:---:|:---:|---:|
| Thickness | ↓ | ↓ ↓ ↑ ↓ | ↓ ↓ ↓ ↓ | 0 |
| Roughness, eight bits | ↑ | ↑ ↑ ↓ ↑ | ↑ ↑ ↑ ↑ | 0 |
| Normal, eight bits | ↑ | ↑ ↑ ↓ ↑ | ↑ ↑ ↑ ↑ | 0 |
| Roughness, continuous | ↑ | ↓ ↑ ↓ ↑ | ↑ ↑ ↑ ↑ | 1 |
| Normal, continuous | ↑ | ↓ ↑ ↓ ↑ | ↑ ↑ ↑ ↓ | 1 |

Within fold 2, thickness drift rose while both eight-bit material drifts fell. Even so, removing any one fold preserved all three pooled eight-bit directions. For continuous frost, omitting fold 3 changed the normal difference to −6.46 × 10⁻⁸. It remained positive for roughness.

After seeing one reversing omission per continuous channel we checked whether they coincided. **The same pair, index 30 in the zero-based selected sequence, reversed both.** Without it, the higher-minus-lower differences changed from +1.04 × 10⁻⁵ to −2.63 × 10⁻⁶ for roughness and from +1.85 × 10⁻⁶ to −3.72 × 10⁻⁷ for normals. We retain it in the primary results. The evidence for the continuous direction depends on sample composition.

## Checks and scope

Run `python -B penalties/influence.py` from the repository root. The [calculation](influence.py) recovers the four original folds and checks pooled RMS against the two released comparisons. The [second calculation](verify_influence.py), run with `python -B penalties/verify_influence.py`, uses the original predictor and material, separately evaluates each schedule and history cell, and recomputes all 820 single-pair exclusions by direct summation. It checks the 45 score rows, concentration summaries and 54 joint cells and prints every reversing index. The [figure](paired_figure.py) uses only those joint counts.

These omissions measure the sensitivity of scores on fixed predictions. The omitted observations may still influence the fits used to predict other pairs. The four fits share training data. No statistical independence, perceptual threshold or extension to unseen climates follows from this exercise. The earlier joint decision remains a failure.

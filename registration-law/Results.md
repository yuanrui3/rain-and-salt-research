# Identical shift histograms allowed both zero and 48% joint wins

**The neural material beat the fitted table on all four comparisons for 27.69–27.72% of independent uniform shifts. With the same horizontal and vertical distributions, we found one pairing that never gave the network all four wins and another that gave it all four in 123 of 256 equally likely cells.** Only the dependence between the two coordinates changed.

[Design published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/8bfe7f7b189f77559069ad95bf355dc23dc749d7/registration-law/Plan.md) · [Exact bounds and eight assignments](results.txt) · [Underlying material comparison](../shared-shift/Results.md)

![Two distributions select one cell in every row and column. On the left every selected cell avoids the neural four-way win. On the right 123 of 256 selected cells fall inside.](dependence.svg)

A draw translates the synthetic reference horizontally and vertically by up to 2.5 mm per axis. We use the same translation at all sites, in both branches and at both times. The four comparisons measure how well each material reproduces the effect of stamping a film, using roughness and shading normals at eight and twelve seconds. A joint win requires strictly smaller mean squared response error on every comparison. Mixed outcomes and ties count against both methods.

To sample either illustrated law, choose one of its 256 occupied cells uniformly and then sample uniformly inside the cell. Each horizontal bin and each vertical bin occurs exactly once. Every selected cell in these two examples has a certified interior decision. Cell edges have probability zero. Neither distribution estimates the errors of an actual camera.

## How far could the probability move?

The intervals enclose the lowest and highest possible probabilities. We round lower endpoints down and upper endpoints up in percent. The primary grid has 128 magnitude bins on each half-axis. The [exact report](results.txt) retains the coarser 64-bin check and the two directions of change separately.

| Four-way winner | Dependence allowed | Infimum (%) | Supremum (%) | Largest absolute change from independence (percentage points) |
|---|---|---:|---:|---:|
| Neural | Any | 0 | 48.046–48.438 | 27.693–27.716 |
| Neural | Magnitudes only | 19.921–20.704 | 34.375–34.766 | 6.990–7.794 |
| Table | Any | 0 | 0–1.172 | 0.004–1.168 |
| Table | Magnitudes only | 0 | 0–0.782 | 0.004–0.777 |

The neural comparison cleared the prespecified ten-point threshold when dependence was unrestricted. Both a decrease and an increase of at least ten points were feasible. Under the second rule each direction sign was an independent fair draw, also independent of the magnitudes. This excluded a ten-point change. Two feasible laws in this family still gave neural win rates of 20.703125% and 34.375%, despite zero correlation under both. The fair-sign calculation addresses a subset of uncorrelated laws.

Neither family allowed the table's win rate to move by ten points. A zero lower endpoint for its supremum reflects the coarse certificate. The independent law itself establishes a small positive probability. Separately optimized bounds for the two events need not come from the same pairing.

## Checks and scope

The [calculation](calibrate.py) recovered the original area results exactly. It rechecked both materials against omission throughout the translation square and the null ties at two, fourteen and sixteen seconds. At both resolutions a separate vertical sweep agreed on every joint cell count. Each optimization produced a permutation and matching integer dual bound. A [separate reader](check_laws.py) rebuilt the event grids by tent interpolation and checked the eight saved permutations, both marginal distributions and the zero covariance of every fair-sign example.

The probabilities refer to these synthetic fields with the stated dimensions and interpolation. An area statistic alone cannot tell us the joint law of registration error. For a paired capture, retaining both components of each measured residual together would permit a direct estimate. A four-way win probability also cannot tell us which material has smaller expected error or whether a player could see the difference.

From the repository root, after the [invented checks](README.md#reproduce-the-invented-checks), run

```sh
python -B registration-law/test_calibrate.py
python -B registration-law/calibrate.py
python -B registration-law/check_laws.py
python -B registration-law/figure.py
```

The summary and permutations use exact fractions. For a decrease, the low entry of the witness file names a permutation minimizing the upper envelope. For an increase, the high entry maximizes the lower envelope. Each line includes both achieved probability bounds for its permutation, followed by the zero-based column selected in each row.

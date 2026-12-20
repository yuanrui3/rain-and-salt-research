# What the snow comparison requires of the detector

**All three specimens exclude the flat reflection family at 5% if opposite rays receive equal weight.** They still exclude it when up to a tenth of each view's weight can be unmatched. With no symmetry restriction, all three can fit this pair at 5%. We do not know the detector's actual angular response.

[Design published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/e92e5ec68fce0393cc854e0f75febbe32d5b5081/aperture-balance/Plan.md) · [Exact bounds and decisions](results.txt) · [Earlier unrestricted analysis](../receiver/Results.md)

![Intervals for minimum error in three snow samples. At symmetry and at a limit of one tenth, all intervals lie above five percent. With arbitrary weights, all lie below it.](sensitivity.svg)

## What does symmetry change?

Consider a detector that collects light from a small cone. With no restriction it can favour a different edge in each of two views. Requiring equal weight at opposite offsets removes that option. This still allows arbitrary radial sensitivity, dependence on orientation and different weights in the two views. A ring, a central point and two equally weighted opposite points all qualify.

We kept the original 700 nm comparison. With the light at 30° zenith, A is the view at 45° zenith and 0° relative azimuth. B is at 70° and 60° respectively. The measured A/B ratios range from 1.137 to 1.157. At a 2.05° half-angle and equal opposite weights, our upper bound on A/B for the specified flat GGX mixture is 1.009054. Even the closest specimen still requires more than a 5.97% relative change to at least one reading, allowing a free common scale.

The table gives outward bounds on the largest possible model ratio at the full aperture. The last three columns answer whether the pair **rules out** this family when each reading may change by up to 5%. A “No” means the pair alone admits a fit. An open decision means the numerical bounds straddle the threshold.

| Limit on unmatched weight | Largest A/B | S1 | S2 | S3 |
|---|---:|---|---|---|
| 0 | 1–1.009054 | Yes | Yes | Yes |
| 1/10 | 1–1.017562 | Yes | Yes | Yes |
| 1/4 | 1–1.030424 | Yes | Yes | Open |
| 1/2 | 1.011603–1.052127 | Open | Open | Open |
| 3/4 | 1.033204–1.074172 | Open | Open | No |
| 1 | 1.055128–1.096565 | No | No | No |

At 1% all 18 full-aperture comparisons exclude the family. At 2% the only open decision is S3 with unrestricted weights, and the other 17 exclude it. At the 1.025° control radius the only open decision across the three thresholds is S3 at 5% with unrestricted weights. Every other control comparison excludes, including all at zero radius.

The unmatched fraction is the total variation distance between a view's angular weights and their half-turn. A limit of 1/10 means at least 90% of the weight can be assigned symmetrically. It places no limit on total light near the rim. The bars show uncertainty in the numerical optimization. They do not describe experimental variability. We keep the original grid and leave all open decisions unresolved.

These results apply to the [specified reflection law](../cross-view/Plan.md), two directions and a fixed normal. They cannot establish that the physical detector has any particular symmetry, locate a threshold between the six settings, identify the cause of the discrepancy or demonstrate an advantage for learned shading. Calibrating the angular response would make this comparison more informative.

[Does knowing only the detector’s mean direction suffice?](../centroid/Results.md) A distribution can have a centred mean without assigning equal weight to opposite rays. The same exclusion survives exact centring.

## Verification

From the repository root with Python and NumPy run

```sh
python -B aperture-balance/test_symmetry.py
python -B aperture-balance/measure.py
python -B aperture-balance/audit.py
python -B aperture-balance/figure.py
```

The [optimizer](paired.py) takes averages of reciprocal denominators over reflected pairs. The [geometry check](geometry.py) verifies all partners against reversed grid order and a half-turn on the ring, checks 2,048 synthetic reciprocal extrema, and compares every ratio bound to a separate floating point evaluation within 10⁻⁹. Both bounds are nondecreasing in the limit. Zero radius returns exactly one. The free case recovers the [previous bounds](../receiver/results.txt) exactly at all radii. Width indices count steps of 1/2,048 in squared width. Zero denotes a limiting ratio, with strict compatibility requiring enough margin to persist at positive width.

The [audit](audit.py) recomputes every error interval and all 162 decisions from nominal discrepancies using contrast coordinates. It rejects five damaged records. The complete reproduction compares both the score and the chart with the released files.

Derived from [Dumont et al. (2021), PANGAEA 935028](https://doi.org/10.1594/PANGAEA.935028), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We reused the [original selection](../snow-angle/Plan.md) through the three [published red comparison bounds](../cross-view/bounds.txt). No additional scans or pairs were selected.

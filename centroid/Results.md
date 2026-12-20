# The snow comparison needs less than detector symmetry

**A detector whose mean ray points along its nominal axis is enough to rule out the specified flat reflection model for all three snow samples at 5%.** The two views may give very different weights to opposite sides of their apertures. For the closest sample, at least one measured brightness would still need to change by more than 5.44%, even with a free common scale.

The result is conditional. We do not know the instrument's actual mean direction. Allowing each view a mean displacement up to a tenth of its tangent radius leaves the third sample unresolved. That result is close to the cutoff, and the interval still contains 5%. We kept the original grid.

[Published design](https://github.com/yuanrui3/rain-and-salt-research/blob/0d5313bbde49725ac66bdb767b52062ce594f9c7/centroid/Plan.md) · [Exact ratio bounds and all 81 decisions](results.txt) · [Earlier symmetry test](../aperture-balance/Results.md)

## Results at a 2.05° half-angle

The table gives outer bounds on the largest brightness ratio the specified family can produce and the minimum relative error required to match each measured pair. Each reading can move in either direction by that fraction. Intervals are rounded outward.

| Maximum mean displacement | Largest A/B | S1 | S2 | S3 |
|---|---:|---:|---:|---:|
| Zero | 1–1.019915 | 6.30–7.29% | 6.00–6.99% | 5.44–6.43% |
| 10% of radius | 1–1.029202 | 5.85–7.29% | 5.54–6.99% | 4.99–6.43% |
| Unrestricted | 1.055128–1.096565 | 2.68–4.62% | 2.38–4.31% | 1.82–3.76% |

At 1% all nine comparisons exclude the family. At 2% the only unresolved comparison is S3 with unrestricted weights. At 5% all three unrestricted cases allow this pair alone. In the 1.025° and zero-radius controls all decisions exclude the family except S3 with unrestricted weights at 1.025° and 5%, which remains unresolved.

## Why the mean matters

Within a small aperture a change in viewing direction can brighten one side and darken the other. A linear change cancels in the average whenever the mean offset is zero, regardless of how the rays are distributed. We bound the remaining nonlinear variation over every cell. With a nonzero mean we also allow a contribution proportional to the slope and the displacement limit.

The [previous 10% condition](../aperture-balance/Plan.md) required at least 90% of the weight to be matched by its reflection. That implies the current 10% condition. The reverse implication fails. The wider interval for S3 cannot establish that any such detector fits. It records where this bound stops deciding.

These are retrospective sensitivity calculations at 700 nm for the same two views of three specimens, with a fixed normal and [specified mixture of GGX lobes](../cross-view/Plan.md). A discrepancy cannot identify its physical cause or demonstrate that a learned shader does better. A useful calibration would measure the mean direction of the receiver response at both views, together with its uncertainty.

## Reproduction

The [data attribution and measurement conventions](../snow-angle/Results.md#verification-and-provenance) are unchanged. This calculation uses the three derived ratios from the [nominal test](../cross-view/bounds.txt) and previously certified lower witnesses. Run from the repository root.

```sh
python -B centroid/test_moment.py
python -B centroid/measure.py
python -B centroid/audit.py
python -B centroid/test_claims.py
```

The [integer calculation](geometry.py) and [independent floating point check](independent.py) agreed within 10⁻⁹ on all 18,432 interval ratios. The first implementation of the floating point check mistakenly chose the looser plane at the final comparison. The discrepancy stopped scoring. We fixed that choice to follow the published design and added a check against the unrestricted plane. No readings, thresholds, slopes or partitions changed. The [audit](audit.py) reconstructs the decisions directly from the nominal discrepancies and rejects 135 altered entries.

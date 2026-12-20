# Two degrees of shared tilt changed what two snow readings could exclude

**At the primary 2° limit the same two measurements became compatible at 5% for all three specimens.** All three still exclude the model at 1%. All three 2% decisions remain unresolved. In the [earlier comparison](../cross-view/Results.md), fixing the normal to vertical excluded the model at 5% for all three specimens.

The normal stays fixed across both cameras. The model allows a constant diffuse term, a nonnegative mixture of the specified GGX lobes, free common scale and normal-incidence Fresnel values up to one. This is a permissive test of one pair of directions under nominal point rays. It estimates neither snow orientation nor material parameters. It does not establish a fit to a full sweep, to a finite detector aperture or to rendered footage.

[Design published before calculating bounds](https://github.com/yuanrui3/rain-and-salt-research/blob/e40bb0024fb92060439650d82cd75d63db3ebdb6/normal-tilt/Plan.md) · [Exact ratio bounds and decisions](results.txt)

## Minimum error for this pair

Intervals bound the smallest maximum relative change to the two readings. Percentages are rounded outward. They reflect uncertainty in the optimization bound. They are not confidence intervals.

| Tilt allowed | S1 | S2 | S3 |
|---|---:|---:|---:|
| 0° | 7.285–7.286% | 6.983–6.984% | 6.427–6.428% |
| 1° | 5.586–6.720% | 5.284–6.418% | 4.727–5.861% |
| 2° | 1.953–4.260% | 1.649–3.957% | 1.091–3.399% |
| 5° | 0% | 0% | 0% |

At 1° the third specimen is unresolved at 5%. A strict exclusion for the other two survives. At 5° all three ratios can be matched exactly in this family. We kept the prescribed grid and all four unresolved decisions.

## What the compatible case uses

For a tilt limit of 2°, one witness tilts the shared normal by 1.98° toward azimuth zero. In the limit of vanishing squared width with Fresnel set to one, the model ratio is at least 1.062599. This strictly clears the target at 5% for each specimen, so some positive width still clears it by continuity. A constant diffuse component can then reduce the ratio toward one. The witness is an existence argument under extreme parameters. It is not a recommendation for a snow shader.

Allowing a different normal for each view would relax the test further and lose registration. Here each upper bound uses the same orientation box for both views. The [finite-aperture](../receiver/Results.md) and [centroid](../centroid/Results.md) experiments varied detector weights with a vertical normal. We did not combine those relaxations.

## Reproduction

Run `python -B normal-tilt/test_tilt.py`, `python -B normal-tilt/report_tilt.py` and `python -B normal-tilt/audit_tilt.py` from the repository root. The [interval calculation](tilt.py) reuses the [receiver arithmetic](../receiver/cone.py). An [independent vector check](verify_tilt.py) verifies projections, the width search and the witness. The [integer audit](audit_tilt.py) checks all 36 [decisions](report_tilt.py) and 12 error intervals. [Geometry controls](test_tilt.py) include a reflection and a deliberately inconsistent normal choice.

Derived from [Dumont et al. (2021), PANGAEA 935028](https://doi.org/10.1594/PANGAEA.935028), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with [original selection and attribution](../snow-angle/Plan.md#source-and-geometry). We used only the previously derived 700 nm ratios and computed the tilt sensitivity retrospectively.

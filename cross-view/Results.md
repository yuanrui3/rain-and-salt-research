# A flat snow model fails when the viewing height changes

**At 700 nm all three specimens contradict the specified flat material at 5% tolerance.** Each of the nine complete sweeps had passed the [within-sweep shape test](../joint-shape/Results.md) at 1%. Requiring the same material at different viewing zeniths reveals a mismatch that the separate sweeps missed.

A single pair of directions gives the strongest lower bound for each specimen. With illumination at 30° zenith, compare A (45° viewing zenith, 0° relative azimuth) with B (70°, 60°). The model requires A to be at most as bright as B. The measured bidirectional reflectance factor was **13.7% to 15.7% higher** at A.

| Specimen | Largest within-sweep tolerance | Measured A / B | Required change for at least one direction |
|---|---:|---:|---:|
| S1 | 0.972761% | 1.157151 | ≥ 7.285116% |
| S2 | 0.193222% | 1.150149 | ≥ 6.983208% |
| S3 | 0.614319% | 1.137369 | ≥ 6.427028% |

The percentages at right are lower bounds rounded down. They allow both measurements to change. If A can fall and B can rise by at most a fraction r of their respective readings, the first point where A can equal B is r = (A−B)/(A+B). A common multiplicative calibration factor cancels.

[Design fixed before cross-view scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/9ba46a4dfffa8e742020013198e4b4261764457b/cross-view/Plan.md) · [Group results, witness pairs and omitted directions](counts.txt) · [Exact intervals for the strongest pair bounds](bounds.txt)

## Why this pair rules out even a mixture

The assumed material adds a constant diffuse response to nonnegative isotropic GGX lobes on one flat normal, each with separable Smith masking and Schlick Fresnel. For A relative to B, the Fresnel ratio is at most one for every allowed value at normal incidence. Over the full range of squared widths, the distribution ratio decreases while the masking and denominator ratio increases. Bounding these two factors at opposite ends of each of the 2,048 prescribed intervals gives a product **below 0.966** everywhere. A [second check](test_pairs.py) verifies this by integer cross multiplication. Constant diffuse reflection gives a ratio of one. Adding the lobes cannot reverse the ordering.

This deduction depends on the specified law, a common normal and unchanged parameters across views. Adjusting a scalar roughness alone, or adding more such lobes, cannot remove this particular discrepancy. The experiment does not identify the cause. Angular calibration, footprint changes, aperture, surface structure and light transport within the snow all merit attention. It supplies no evidence that a learned normal field will solve the problem.

A [finite-aperture check](../receiver/Results.md) relaxes the single-ray assumption. Under arbitrary nonnegative detector weights the same pair still excludes the family at 1% for each specimen, but no longer excludes it at 5%.

## Which bands exclude the family?

Each count is out of three specimens. Thresholds are strict relative error limits for the printed measurements. No decision was unresolved.

| Wavelength | Ordered pairs per specimen | Above 1% | Above 2% | Above 5% |
|---|---:|---:|---:|---:|
| 700 nm | 294 | 3 | 3 | 3 |
| 900 nm | 294 | 3 | 3 | 3 |
| 1300 nm | 98 | 3 | 1 | 0 |
| 1500 nm | 98 | 3 | 3 | 2 |

The cross-view and within-sweep tests impose different necessary conditions. At 1500 nm the cross-view comparison alone does not reject S3 at 5%, while the earlier within-sweep test does. Both results stand. Infrared comparisons do not measure visible fidelity.

The 2,352 directed comparisons reuse the same 30 complete sweeps. There are only three specimens. We retained the 18 earlier omissions with a missing 0° entry. This retrospective comparison neither estimates instrument error nor establishes performance on a new specimen. It gives no direct verdict on an engine, a physical snow simulation or perceived image quality.

## Reproduction

From the repository root the first three commands check the synthetic controls, archived bounds, thresholds and witness. The fourth requires the [three external optical files](../snow-angle/Results.md#verification-and-provenance). It verifies the original hashes and regenerates the earlier joint results before scoring. The source replay compares both endpoints of each group bound against a second calculation to absolute tolerance 10⁻¹⁰ and requires every threshold decision to agree.

```sh
python -B cross-view/test_bound.py
python -B cross-view/measure_pairs.py
python -B cross-view/test_pairs.py
python -B cross-view/measure_pairs.py --source "/path/to/optical measurements"
```

Each interval brackets the maximum of the pairwise lower bounds. Its upper endpoint does not bound the error of a fitted material. The indicated witness is the first directed pair attaining the largest lower endpoint. The table rounds intervals outward. The label `open` indicates no rejection by that test.

Derived from [Dumont et al. (2021), PANGAEA 935028](https://doi.org/10.1594/PANGAEA.935028), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [full attribution and selection](../snow-angle/Plan.md#source-and-geometry) and the [source article, §2.3 and Figure 13](https://tc.copernicus.org/articles/15/3921/2021/). We retained the same band and angle selections, converted wavelength units and computed new ratio bounds and summaries.

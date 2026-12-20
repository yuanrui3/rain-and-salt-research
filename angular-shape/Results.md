# What a rising snow response can hide

**At 700 nm none of the nine complete sweeps ruled out the flat shader at 5% by this test.** No individual inequality required even a 1% adjustment. The largest single lower bound was 0.972761% for specimen S1 at a 70° viewing zenith. It came from the third divided difference at relative azimuths 0°, 60°, 120° and 150°. The [earlier order test](../snow-angle/Results.md) gave a maximum of 0.358455% (rounded) across the same nine sweeps.

The stronger test changes the infrared result. At **1500 nm**, the order test alone ruled out the family in one of six complete sweeps at 5%. The third-order test ruled it out in all six. Five of these six first crossed 5% at a higher order than the original test. This comparison describes the printed reflectances. Infrared discrepancies cannot establish a visible defect in a game.

[Design fixed before higher-order scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/c6e649b2b876ad5e46db69c2d8dd1ef94d3b4817/angular-shape/Plan.md) · [All individual sweeps and counts](counts.txt) · [Exact bounds and maximizing angles](bounds.txt)

## How many sweeps exceed 5%?

Each column counts complete sweeps whose worst inequality of that order requires **more than** 5% of at least one reading. The last column gives the strongest individual bound in the band, rounded for display. Orders and thresholds were fixed in the [plan](Plan.md).

| Wavelength | Complete | Missing | Order 1 | 2 | 3 | 4 | 5 | 6 | Any | Largest bound |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 700 nm | 9 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.972761% |
| 900 nm | 9 | 3 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.666190% |
| 1300 nm | 6 | 6 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0.588909% |
| 1500 nm | 6 | 6 | 1 | 5 | 6 | 2 | 0 | 0 | 6 | 12.439887% |

For example, S3 at 1500 nm and 60° viewing zenith was already nondecreasing. A second-order constraint required 2.870412%. A third-order constraint required 5.003865%, barely beyond the threshold. A fourth-order constraint gave 5.271830% on overlapping readings. The comparisons share directions and must not be counted as independent observations.

## Interpretation

These are lower bounds on what a **single** consistent curve must concede. Each inequality may allow a different correction to the same reading. Passing every inequality individually does not exhibit a jointly feasible curve, much less a fitted material. The primary result is negative. Neither it nor the infrared diagnostic establishes what changing the surface normals would achieve.

We retained every complete sweep from the earlier study. The 18 exclusions each lacked the 0° azimuth. Instrument uncertainty, finite angular aperture, changing footprints and departures from the specified reflection family remain possible explanations. The thresholds are sensitivity choices. No new specimens or blind predictions are involved.

## Independent checks and replay

The [implementation](shape.py) evaluated 120 subsets per sweep, 3,600 inequalities in total. The exact representation stores each bound as `a:b` for a + b√3. Entries alternate bounds and sorted maximizing sequences of azimuths in degrees for orders 1 to 6. A dash denotes no positive bound. The count table groups each order's three strict thresholds at 1%, 2%, 5%, followed by the same counts across all orders. The lower section records all maximizing orders and the first crossing at each threshold.

We checked every value against 96-digit interval recursion without explicit weights. At positive maxima the exact upper endpoint reached zero at the bound and remained negative after reducing that bound to 1 − 10⁻¹⁸ times its value. Every first-order value and witness matched the earlier results. The [independent recount](test_report.py) uses 84-digit decimal arithmetic. The default offline checks exercise synthetic data, archived bounds and counts. To regenerate from the three original files, follow the [source instructions](../snow-angle/Results.md#verification-and-provenance) and run from the repository root.

```sh
python -B angular-shape/test_shape.py
python -B angular-shape/test_exact.py
python -B angular-shape/test_report.py
python -B angular-shape/report.py --source "/path/to/optical measurements"
```

Derived from [Dumont et al. (2021), PANGAEA 935028](https://doi.org/10.1594/PANGAEA.935028), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [full attribution and scan selection](../snow-angle/Plan.md#source-and-geometry). We converted wavelength units, selected angles and bands and computed new angular bounds and counts. Original scans are external.

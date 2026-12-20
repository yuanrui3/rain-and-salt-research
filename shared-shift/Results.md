# The material that won at perfect alignment seldom won all four comparisons after a shift

**At zero offset the fitted table reproduced the contact effect more accurately than the network on both roughness and normals, at both 8 and 12 seconds.** That four-way lead occupied about 0.005% of the allowed translation square. The network won all four comparisons across 27.693% to 27.716% of the square. Elsewhere the winner usually depended on which channel or time we examined.

[Design published before scoring the areas](https://github.com/yuanrui3/rain-and-salt-research/blob/4c40df5d2294e737c53190e919fb04e836dc0a7d/shared-shift/Plan.md) · [All pattern bounds and partial counts](results.txt) · [Earlier marginal bounds](../shift/Results.md)

## What changes when the reference moves?

In the [synthetic replay](../contact/README.md), we stamp a film at three seconds in one branch and skip the stamp in another. Both branches undergo the same partial wash and subsequent drying. At eight seconds some sites still carry film on both branches. At twelve seconds only the stamped branch retains film. We measure the change caused by stamping at the same 165 interior sites throughout.

The horizontal and vertical axes below specify one translation applied to **both reference branches at both times**. Every comparison at a given point uses that same translation. The first two panels each require the indicated method to win on roughness and the three-component normal. The last panel requires both wins to persist across both times.

![The region where the network wins on both channels changes as the film dries. Only parts of it overlap across times.](alignment.svg)

At every allowed translation, both materials still beat a prediction of no stamp effect on both channels at both active times. All three methods tied before stamping at 2 seconds, after physical removal at 14 seconds and after record eviction at 16 seconds.

## How much of the square supports each ranking?

Each percentage is an area fraction with the same 5 mm by 5 mm denominator. We rounded the bounds outward. A row requiring several wins can leave a large region in which different comparisons favour different methods.

| Required wins | Network | Fitted table |
|---|---:|---:|
| Both times and channels | 27.693% to 27.716% | 0.004% to 0.006% |
| Both channels at 8 s | 60.201% to 60.240% | 0.741% to 0.748% |
| Both channels at 12 s | 53.675% to 53.691% | 0.004% to 0.006% |
| Roughness at 8 s | 76.368% to 76.394% | 23.606% to 23.632% |
| Normal at 8 s | 83.085% to 83.105% | 16.895% to 16.915% |
| Roughness at 12 s | 53.675% to 53.691% | 46.309% to 46.325% |
| Normal at 12 s | 99.994% to 99.996% | 0.004% to 0.006% |

Of the 16 possible strict patterns, **nine occurred and seven were impossible**. All seven exclusions had the same form. The table could not win the normal comparison at twelve seconds while losing any other comparison. This statement concerns strict outcomes. It does not classify isolated ties.

![The central crop magnifies the small region around zero where the fitted table wins all four comparisons.](detail.svg)

The close-up shows the central 512 × 512 cells of the fine grid, chosen after inspecting the results. All 3,131 cells that certify the table's joint win and all 326 additional cells that could contain it lie in this crop. Both counts use the full denominator of 67,108,864 cells. The close-up changes only the display scale.

## How the bounds work

We keep predictions fixed. A win requires lower mean squared error in the signed stamped-minus-unstamped change, using the interpolated scalar or vector components without renormalization. The difference between two squared losses is affine in the reference change. Within each quadrant the reference varies bilinearly with the offset. We reconstructed the nine corner and axis values by interpolating paired loss differences and independently by translating the reference before subtracting losses. Both calculations agreed exactly on the stored binary inputs.

For each score difference, nonnegative corners with at least one positive value certify a positive interior. The corresponding rule holds for negative signs. If all four corners vanish the cell is tied. We refine cells with uncertain signs. For the lower area bound, count only cells certifying every requested sign. For the upper bound, include cells where none of those signs has been ruled out. Projecting to fewer channels can resolve a cell whose other signs are unknown. Boundaries have zero area.

We report depths 8 and 12, corresponding to 512 and 8,192 cells across the whole square. The fine calculation left 39,832 cells with at least one unresolved sign. Each strict pattern with a positive lower bound occurs on an open region. A strict pattern with zero upper bound cannot occur even at an isolated offset, since a strict inequality persists in a neighbourhood. The [plan](Plan.md) gives the two independent counting procedures and the control checks.

## Limits

A connected patch of offsets can rank a less accurate predictor first because misalignment changes the target. The area fractions do not give the frequency of camera errors. At a known zero offset the table retains its lead, however small its region. The result concerns this constructed film, fixed predictions and one common displacement. It does not establish visual quality, sensor precision or behaviour under independent camera motion.

## Reproduce

Run the [original registration checks](../shift/Results.md#verification), then from the repository root run

```sh
python -B shared-shift/test_area.py
python -B shared-shift/test_corners.py
python -B shared-shift/test_readout.py
python -B shared-shift/test_study.py
python -B shared-shift/test_figure.py
python -B shared-shift/test_verify.py
python -B shared-shift/study.py
python -B shared-shift/verify.py
python -B shared-shift/figure.py
python -B shared-shift/detail.py
python -B shared-shift/test_report.py
```

[study.py](study.py) regenerates [results.txt](results.txt). The signs are ordered by roughness then normal at 8 seconds, followed by the same two at 12 seconds. A minus sign favours the network, a plus favours the table, a zero indicates a tie and a question mark denotes an unresolved cell. The first line records the unshifted ranking. [verify.py](verify.py) enumerates possible completions of partial patterns and prints the table. The two figure scripts print SVG.

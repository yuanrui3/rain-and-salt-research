# Does the best frost forecast also minimize shading error?

**The [joint test](TransferPlan.md) failed.** Among all placements minimizing the pooled frost error, the smallest achievable roughness error exceeded its own minimum by 0. The corresponding excess for the change in normal was 0. The test requires both excesses to be greater than 1e−12. A zero excess means the two objectives can share a minimizer.

The experiment holds all fitting inputs and model coefficients fixed. A cut can move between consecutive occupied fitting readings without changing a single fitting rank. An excluded reading in that gap can switch ranks. Each placement uses one table per fold for both numerical steps. A different table may minimize each column.

## Error in the response to automatic defrost

The two fixed placement rules use the upper end or the lower integer midpoint of each gap. All other rows use the excluded outcomes to measure sensitivity. They cannot be used as estimates of accuracy for a learned placement rule. Min and max refer to the pooled value. The last four rows first minimize frost error and break exact ties using the indicated shading quantity.

| Placement | 2 s frost | 2 s roughness | 2 s normal | 10 s frost | 10 s roughness | 10 s normal | Pooled frost | Pooled roughness | Pooled normal |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| upper | 0.1833508178 | 0.08537134953 | 0.009713674362 | 0.1840009675 | 0.08551330379 | 0.009773913816 | 0.1836758927 | 0.08544232666 | 0.009743794089 |
| middle | 0.1832001057 | 0.0852949275 | 0.009705059999 | 0.1839615847 | 0.08547485628 | 0.009772457025 | 0.1835808452 | 0.08538489189 | 0.009738758512 |
| frost min | 0.182925744 | 0.08515987067 | 0.009691331289 | 0.1834558692 | 0.08525094315 | 0.009745572564 | 0.1831908066 | 0.08520540691 | 0.009718451927 |
| frost max | 0.1835265932 | 0.08544140374 | 0.009722564033 | 0.1843462835 | 0.08565668368 | 0.009792189563 | 0.1839364383 | 0.08554904371 | 0.009757376798 |
| roughness min | 0.182925744 | 0.08515987067 | 0.009691331289 | 0.1834558692 | 0.08525094315 | 0.009745572564 | 0.1831908066 | 0.08520540691 | 0.009718451927 |
| roughness max | 0.1835265932 | 0.08544140374 | 0.009722564033 | 0.1843462835 | 0.08565668368 | 0.009792189563 | 0.1839364383 | 0.08554904371 | 0.009757376798 |
| normal min | 0.182925744 | 0.08515987067 | 0.009691331289 | 0.1834558692 | 0.08525094315 | 0.009745572564 | 0.1831908066 | 0.08520540691 | 0.009718451927 |
| normal max | 0.1835265932 | 0.08544140374 | 0.009722564033 | 0.1843462835 | 0.08565668368 | 0.009792189563 | 0.1839364383 | 0.08554904371 | 0.009757376798 |
| frost then roughness min | 0.182925744 | 0.08515987067 | 0.009691331289 | 0.1834558692 | 0.08525094315 | 0.009745572564 | 0.1831908066 | 0.08520540691 | 0.009718451927 |
| frost then roughness max | 0.182925744 | 0.08515987067 | 0.009691331289 | 0.1834558692 | 0.08525094315 | 0.009745572564 | 0.1831908066 | 0.08520540691 | 0.009718451927 |
| frost then normal min | 0.182925744 | 0.08515987067 | 0.009691331289 | 0.1834558692 | 0.08525094315 | 0.009745572564 | 0.1831908066 | 0.08520540691 | 0.009718451927 |
| frost then normal max | 0.182925744 | 0.08515987067 | 0.009691331289 | 0.1834558692 | 0.08525094315 | 0.009745572564 | 0.1831908066 | 0.08520540691 | 0.009718451927 |

Each step averages 1,024 histories from four folds of 512 previously inspected synthetic nights. Predictions use the difference between idling with automatic defrost and remaining parked. Shading errors compare the frozen neural material on predicted endpoints to the analytic material on simulation endpoints at 64 registered sites. Normal error uses Euclidean distance between changes of unit normals. These errors include material mismatch.

## Why the search is exact for the computed losses

A reading can change rank at only one cut. Within a gap, moving past an excluded tick changes the loss by the sum of the affected observations' increments. Every observation belongs to at most one such sum. Minimizing a sum over disjoint gaps therefore reduces to choosing a minimum separately in each gap. The same argument applies to the secondary criterion restricted to ties. Exact sums preserve ties in the computed binary64 observation losses. They give no guarantee about floating point differences on other systems.

The [archive](transfer.txt) lists all integer cut vectors and exact fractions. Separate replays check the fitting ranks, placement rules, fixed collision counts and each witness's response scores. The [earlier collision bound](SlackResults.md) applies even when forecasts of separated histories are inaccurate. This experiment uses code ranks and cannot establish performance of a decoder that recomputes physical bin midpoints as thresholds move.

Run `python -B memory/transfer_score.py` and `python -B memory/test_transfer_report.py`.

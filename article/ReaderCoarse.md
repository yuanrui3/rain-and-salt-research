# Zero drift can hide two different errors

Suppose a model overstates roughness by 0.01 at both wet-first and dry-first endpoints. Its mean endpoint error is 0.01. Subtraction cancels the bias, so its contrast error is zero. If instead the two biases are +0.01 and −0.01, the mean endpoint error is still 0.01 but the contrast error becomes 0.02. Both examples have zero drift if the same errors recur under the other update schedule.

In the [pond comparison](ShortPaper.md), we applied the fixed neural material to the coarse solver’s frost values. The reference used the analytic material and ten-second replay. Both used the same reference coverage for each history. Here is what the coarse prediction got wrong.

| Update time | Mean absolute endpoint error | Mean absolute contrast error |
|---|---:|---:|
| Early | 0.00057884588 | 0.00030610371 |
| Late | 0.00057884588 | 0.00030610371 |

For each schedule, the endpoint mean covers 164 pairs × 2 histories × 16 sites. The contrast mean covers 164 pairs × 16 sites. Both include sites with zero coverage. At each site we subtract the dry-first residual from the wet-first residual **before** taking its absolute value. A residual is predicted roughness minus reference roughness.

Moving the update changed none of the 328 eight-bit frost codes. With fixed coverage, phase and sites, the roughness contrast therefore stayed constant across schedules. This explains zero drift. It does not imply equal physical states or agreement with the reference. The solver’s [thickness contrast drift](../penalties/weather.txt) was 0.00041013 mm.

We reused the original simulation endpoints and material evaluator. We recomputed the frost and coverage codes, site coordinates and reductions independently and matched the named archive columns at eleven decimal places. This checks scoring and interpretation on previously examined synthetic data. It provides no independent validation of ice physics.

[Plan](ReaderCoarsePlan.md) · [Replay](reader_coarse.py) · [Scores](reader-coarse.txt) · [Tests](test_reader_coarse.py)

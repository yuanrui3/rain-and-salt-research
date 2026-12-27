# One fit in 128 admits a common decision per storm

With access to the reference, **one of 128 fits** could beat the unblended coarse solver on all six mean material errors using one blend weight per storm pair. Each weight applied to both weather orders, both material channels and all 16 sites. The six scores measure wet-first, dry-first and wet-first minus dry-first error for roughness and for normalized normals. Each must improve by more than 10⁻⁹. Giving the [coarse solver the same blending freedom](CoarseBlend.md) leaves its scores unchanged at the displayed precision.

The count concerns these inspected synthetic pairs only. The saved weights [lost both contrast improvements under predicted coverage](WitnessCoverage.md). A player or forecaster would not know the best blend. The test operates on outputs after material evaluation. It does not establish that a simulation could achieve those outputs, and it does not close the thickness gap.

## Accounting for every fit

| Check | Fits ruled out | Remaining |
|---|---:|---:|
| [Independent endpoint minima](EndpointFloor.md) | 123 | 5 |
| [Endpoint and contrast errors together](JointBudget.md) | 2 | 3 |
| [Shared roughness weight](StormChoice.md) | 1 | 2 |
| Shared roughness and normal weight | 1 | 1 |

The earlier tests allow more freedom than the final rule. An exclusion under those conditions still applies when weights must be shared. Both original controls outside the 128 fits failed the first check.

## Why the last unresolved fit fails

The [first two searches](StormChoice.md) failed to find an answer for draw 18027, partition 2, lower weight. We can now rule it out. Weight the wet-first roughness error by 0.122, dry-first roughness error by 0.045 and normal contrast error by 0.833. Any simultaneous improvement would also have to reduce this weighted score below its weighted threshold.

Even the best possible choice per storm misses that threshold. An [independent grid calculation](storm-proof.txt) gives the following bounds in millionths of the weighted score.

| Quantity | Value |
|---|---:|
| Mean minimum at 4,097 grid points using straight chords | 157.960 |
| Deduction for coefficients between grid points | 0.014 |
| Deduction for normalizing the blended normals | 0.005 |
| Lower bound after both deductions | 157.941 |
| Threshold | 157.778 |

Each real coefficient is within 1/8192 of a grid point. The change in error is bounded by that distance times the mean length of the corresponding change in predicted output. Normalization can move a blended normal by at most one minus its chord midpoint length. For a contrast we add the two endpoint allowances. Both deductions favor the proposed blend.

The [original supporting calculation](storm-support.txt) minimized weighted straight-chord errors by slope bisection and bounded the result below with inner products against vectors of length at most one. The [grid audit](StormProofPlan.md) then checked both the original weights and the easier-to-read rounded weights above. The numerical gap exceeds the safety band in both checks. These are floating-point calculations.

## Replaying the success

Draw 18038, partition 1, higher weight passed. We saved its [164 coefficients](storm-weights.txt) in training order. Rounding each to the nearest multiple of 1/255 retained all six improvements. The smallest gain over coarse was about 0.0000010033 in normal contrast error. These coefficients encode choices made using the targets. They are unsuitable as evidence for an online decision rule or general compression ratio.

Run `python -B storm_support_score.py` for the [planned exclusion test](StormSupportPlan.md), `python -B storm_proof.py` for the independent bound and `python -B storm_witness.py` for the [scalar replay](storm-witness.txt). The [export plan](StormWitnessPlan.md) fixes rounding. The included `storm_export.py` documents how the fixed table was obtained.

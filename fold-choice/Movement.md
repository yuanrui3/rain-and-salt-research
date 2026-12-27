# How much error would perfect schedule agreement remove?

Across 64 combinations of training partitions and random features, moving both scheduled contrasts to their midpoint would leave **at least 91.2%** of the original mean error in every comparison. This includes both fitted models and all three channels. Matching the coarse solver would require moving the midpoint itself.

| Channel | Weight | Error retained, original | Error retained, grid | Necessary shift, original × 10⁶ | Necessary shift, grid × 10⁶ |
|---|---|---:|---:|---:|---:|
| Thickness | Lower | 98.4% | 93.9% | 1285 | 910 |
| Thickness | Higher | 98.5% | 95.0% | 1288 | 899 |
| Roughness | Lower | 98.1% | 91.2% | 114 | 28 |
| Roughness | Higher | 97.0% | 92.4% | 95 | 38 |
| Normal | Lower | 97.0% | 94.1% | 8 | 0 |
| Normal | Higher | 95.6% | 94.9% | 8 | 1 |

Each entry is a lower bound rounded down. Grid columns take minima separately. Thickness is in mm before scaling. The zero is a positive gap smaller than the reporting unit. The material units differ, so the sizes of shifts cannot be compared across channels.

## What the bound means

Write P for the midpoint of the two predicted wet-first minus dry-first contrasts and T for the reference contrast. Let M be the mean distance from P to T and C the coarse solver’s full mean error. For any revised midpoint Q, its mean distance to T is bounded above by the revised full error by convexity. If that error is at most C, the triangle inequality gives

    mean ‖Q − P‖ ≥ M − C.

The bound is sharp for unconstrained outputs. Set both predictions to T + (C/M)(P − T). Their error is C on average and their mean displacement from P is M − C. This construction requires the reference and may yield contrasts that no physical material can produce.

The [plan](MovementPlan.md) uses the [thickness](Midpoint.md) and [material](VectorGap.md) tables. Run `python -B movement.py` to regenerate the [bounds](movement.txt) and `python -B test_movement.py` for independent checks. Intervals cover table rounding only. These results do not bound perceptual error or the performance of a new fit.

# Moving along two normal arcs

The [roughness test](JointBudget.md) left three fits. Starting from the individually closest normals, we moved the two blend weights toward a pair chosen for contrast accuracy. A short move sufficed in each fit. With a separate weight for roughness, the same output predictions then beat the coarse solver on all six mean errors.

| Feature draw | Partition | Weight | First passing step out of 100 | Passing steps | Smallest gain × 10⁶ |
|---|---:|---|---:|---:|---:|
| 18027 | 2 | Lower | 13 | 77 | 0.155 |
| 18038 | 1 | Higher | 13 | 78 | 0.117 |
| 18038 | 1 | Lower | 10 | 85 | 0.069 |

## Finding a direction

Before normalizing, the difference of two blended normals traces a parallelogram. Subtracting the reference difference translates this set. We find its closest point to zero by checking the four edges and an interior projection. The smallest projection of its four vertices onto a supporting direction independently bounds the distance from below. We subtract the maximum change from normalizing each chord, bounded by one minus the length of its midpoint. The resulting lower bound concerns contrast alone.

At each of 101 equally spaced steps we interpolate the two blend coefficients, normalize the predictions and measure the endpoint and contrast errors. We record every passing step and use the first. A step of 13 means 13% of the way toward the contrast solution. It does not mean 13% weight on the late schedule.

## Checking the margins

The first roughness construction nearly exhausted one endpoint allowance. For a [separate check](BudgetAuditPlan.md) we moved only halfway from the endpoint minima toward that allocation. We left both normal predictions unchanged. The table gives the smallest improvement over coarse across all six scores with this half step. Even the smallest gain exceeded the tie band of 0.001 in these scaled units. The scores use different coordinates, so this is a numerical check only.

The [plan](NormalPairPlan.md) followed inspection of the roughness results. All choices use the reference. These are feasibility examples for independent output mixtures. They give no evidence that a single physical surface, online estimator or new storm would realize the same improvement.

Run `python -B normal_pair_score.py` and `python -B budget_audit.py` for the [step counts and witnesses](normal-pair.txt) and [half-step checks](budget-audit.txt).

# Did the reported bounds use the best value on the fixed grid?

**All 36 finite bounds passed.** For the remaining 36 comparisons even the least favorable combination of light directions preserved the ranking. The six family decisions stayed the same. These are checks of the [original training calculations](README.md) with the [same grid](Plan.md).

| Independent draws per group | Finite bounds | Impossible failures | Largest absolute log₁₀ difference on the audit run |
|---|---:|---:|---:|
| 1 | 8 | 16 | 3.72 × 10⁻¹⁵ |
| 4 | 8 | 16 | 1.22 × 10⁻¹⁴ |
| 512 | 20 | 4 | 6.25 × 10⁻¹³ |

Each row covers 24 comparisons. The last column compares the archived log₁₀ upper bound with the minimum recomputed from the independent replay. Differences near machine precision can vary across platforms. The original numerical thresholds apply throughout.

## Why check every grid point?

The [original verifier](verify.py) evaluated the chosen parameter by scalar summation. That checks the value at the reported parameter. A valid but unnecessarily loose bound can also pass such a test.

Consider one uniform choice among four signed gaps of 10⁻¹⁰, 0.25, 0.25 and 0.25. Only the first choice fails because a tie counts as a failure. A parameter of zero gives a valid upper bound of one. The best grid value instead gives 0.25 to numerical precision. The new check rejects the loose report even though its arithmetic is correct.

## Reproduction

Run `python -B sampling/grid_audit.py` from the repository root. The [additional check](grid_audit.py) follows the [audit plan](GridPlan.md). It uses the original independent reconstruction of the 512 nights and checks the exact assignment counts again. For finite bounds it evaluates zero and all 145 positive parameters by scalar summation. It compares the minimum with the archive and with the value at the chosen parameter. It then recomputes the six capped sums and the decisions at 0.05 with the new minima.

The checks reuse the original simulations. They do not prove that the best point on the grid is optimal over all real parameters. They provide no interval certificate or new observations. In particular, the upper bound of one for the nightly material family remains inconclusive.

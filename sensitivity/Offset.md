# Which camera offsets weaken the lighting test?

**A shared additive offset cancels when two readings are subtracted. A different offset on each branch can weaken the shape signal even when the measurement retains full rank.** In one of twelve synthetic cases the weakest signal fell from 1.140 to 0.191 noise units when we allowed any offset difference. A smaller, specified offset uncertainty left all twelve decisions unchanged.

This is a local calculation for the [synthetic highlight model](README.md). We have no camera calibration or human detection data. The threshold of one is a diagnostic convention.

## What varies together?

Each branch gives twelve intensity readings of the same surface under different lights. Each reading has its own noise. An additional additive offset is common to all lights on that branch. We compared three cases.

* **Shared** uses the same offset on both branches. It disappears in their difference.
* **Independent** uses an independent offset per branch with standard deviation equal to the base noise σ. A single offset affects every light on that branch.
* **Free** allows any offset difference. We remove that direction from the shape measurement along with the two brightness terms.

Full gives all readings the same noise level. Noisy multiplies the independent noise of the four off-plane lights by ten. The added offset is unchanged. Values below are the shortest signals after compensating for brightness, in noise units per unit of scaled shape change. The exponent p controls highlight width.

| Layout | p | Shared | Independent | Free |
|---|---:|---:|---:|---:|
| Full | 4 | 1.140 | 1.106 | 0.191 |
| Full | 16 | 6.695 | 6.231 | 2.448 |
| Full | 64 | 8.310 | 7.884 | 6.719 |
| Noisy | 4 | 0.839 | 0.837 | 0.181 |
| Noisy | 16 | 1.248 | 1.248 | 1.248 |
| Noisy | 64 | 1.688 | 1.688 | 1.687 |

The table uses σ = 0.001. At σ = 0.010 each unrounded signal is divided by ten. All six higher-noise cases are already below one with a shared offset. Across [all twelve rows](offset.txt) the number below one was seven, seven and eight respectively. All retained rank three. A free multiplicative gain common to the lights of one branch had no further first-order effect. Its derivative is a combination of the existing brightness columns.

## Where the decision changes

Let t be offset standard deviation per branch divided by σ. In Full at p = 4 and σ = 0.001 the minimum reaches one at **t ≈ 2.207**. We computed this boundary after seeing the three cases above. It is specific to this lighting, scaling and covariance model.

First whiten the difference using the original independent reading noise. Project the scaled shape columns and a constant signal of amplitude √2 σ away from the whitened brightness columns. Call the resulting matrix B and vector z. Set G = BᵀB and v = Bᵀz. For a shape change x, fitting the remaining offset amounts to minimizing

    ‖Bx − c z‖² + c²/t²

over c. This gives the information matrix

    G − vvᵀ / (zᵀz + 1/t²).

The limits t → 0 and t → ∞ give Shared and Free here. Increasing t cannot raise the minimum signal. For the crossing row G − I is positive definite. Applying the determinant identity for a rank-one change at eigenvalue one gives

    1/t² = vᵀ(G − I)⁻¹v − zᵀz.

The right side is positive in this row. Only one eigenvalue can reach one from above because the update removes information in at most one direction.

## Checks

The [offset protocol](OffsetPlan.md) preceded scoring. The [threshold protocol](ThresholdPlan.md) followed the three fixed settings. A direct calculation whitens the full covariance before fitting brightness. A second calculation builds the derivatives from angles and removes brightness before the rank-one correction in the original whitened coordinates. Bisection checks the analytic boundary. With unequal noise, projecting out brightness before accounting for **any** noise can reverse the decision in a constructed example.

Run from the repository root with NumPy and assertions enabled.

    python -B sensitivity/test_offset.py
    python -B sensitivity/offset.py
    python -B sensitivity/check_offset.py
    python -B sensitivity/offset_threshold.py
    python -B sensitivity/check_offset_text.py

# The pooled ranking changes within a narrow range of slope budgets

[Plan](DriftOrderBoxPlan.md) · [Search trace](drift-order-box.txt) · [Calculation](drift_order_box.py) · [Certificate replay](test_drift_order_box.py)

On the same 164 inspected storm pairs, every shared scalar response in the [slope family](DriftOrderSlope.md) keeps the joint arm's pooled drift higher when all adjacent slopes stay within **11.96%** of the ramp. At **11.97%** a strictly increasing response gives lower drift. This brackets the onset of a possible reversal to one grid interval. It says nothing about how likely a reversal is.

Only 42 of 255 increments have nonzero rows in the pooled quadratic. The other 213 can absorb any imbalance from those 42 by sharing the opposite total deviation equally. This makes every point in the active box feasible with fixed endpoints. The zero rows refer to this particular signed comparison. They need not be unused by either arm separately.

We scale the increments by 10000 and minimize the sign of zᵀHz on the box centered at 10000 with radius k. If (Hz)ᵢ has a constant weak sign throughout the box, monotonicity permits fixing coordinate i to a minimizing endpoint. This fixes 37 coordinates at the root of each reported search. On each reduced box with center x and half widths w, we use

    xᵀHx − 2 Σᵢ |(Hx)ᵢ| wᵢ − Σᵢⱼ |Hᵢⱼ| wᵢ wⱼ

as a lower bound. A positive value closes the box. A negative center gives a witness after balancing. Otherwise we split a widest interval and check both halves. A proof at a larger radius applies at all smaller radii by inclusion. A negative witness remains feasible at larger radii.

At k = 1196 the proof visited 239 nodes. At k = 1197 a witness appeared within 38 nodes. A separate endpoint calculation checks every reduction and terminal bound in the positive certificates. All reported negative examples replay through the original scalar evaluator. The result depends on the fixed gates, inspected histories and scalar blend. It supplies no bound on a trained vector material, held-out weather or perceived image quality.

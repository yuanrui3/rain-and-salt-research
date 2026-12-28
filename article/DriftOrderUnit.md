# Normalizing the stored vector removes the sign ambiguity here

[Plan](DriftOrderUnitPlan.md) · [Integer results](drift-order-unit.txt) · [Optimizer](drift_order_unit.py) · [Independent check](test_drift_order_unit.py)

The [raw normal result](DriftOrderRound.md) allowed both signs at each registered site. With the same neighboring binary16 choices followed by normalization, **all 16 sites keep a positive squared drift difference**. Even when the choices vary by site, input key and component, the joint arm has higher pooled contrast drift than main. A repeated key at a given site always receives the same triple. The result concerns this ranking on 164 inspected synthetic pairs. It does not imply a visible improvement or lower prediction error.

| Rounding before normalization | Minimum | Maximum |
| --- | ---: | ---: |
| Arbitrary consistent table | 2.160900e-09 | 6.316451e-09 |
| One shared threshold | 3.970103e-09 | 4.203664e-09 |

All 8954 threshold intervals stayed positive. The nearest-even control gave 4.096206e-09. Each displayed estimate differs from the corresponding exact normalized result by less than 4.59e-13, including decimal display rounding.

## Why the sign is certified

Normalization couples the three components. Treat a whole triple as a single variable with at most eight choices. Reuse the signed contrast quadratic, replacing scalar products by dot products. The largest elimination step kept three neighbors. A second calculation breaks index ties in reverse, checks component enclosures by squaring, and recomputes changes in the affected schedule contrasts at every threshold.

For an integer triple y in units of the smallest half subnormal, compute the floor of each component of U y / ‖y‖ with integer square roots, where U = 2⁴⁸. Reject zero vectors. After dividing by U the vector error is less than 2/U. The four-term contrast has norm at most 4 and error below 8/U. Its squared norm changes by at most (8/U)(8 + 8/U). For two arms the bound is below 129/U. Averaging cannot increase this uniform bound. It also bounds the errors of the two extrema, even if the maximizing or minimizing assignments change.

This calculation assumes exact normalization after half storage. A specific device's arithmetic, subsequent packing and lighting remain untested.

# Five bits to save, 24 fractional bits for a worst-case input guarantee

The [16-bit test](MarginPlan.md) failed on the 512 synthetic training nights. Even removing both the cut budget and the limit on histories changing code between integration steps left the same ceiling. For a shared monotone encoder the obstacle here is separating weather orders while preserving every nominal label under perturbation.

| Requirement | Supremum of radius | Smallest b | At 16 fractional bits |
|---|---:|---:|---|
| Earlier partition, midpoint cuts | 4.52677589e-08 | 24 | fail |
| At most two changes | 4.52677589e-08 | 24 | fail |
| Any changes, five bits | 4.52677589e-08 | 24 | fail |
| No cut or change limit | 4.52677589e-08 | 24 | fail |

The original thresholds on occupied values tolerate no positive radius. Moving each into the middle of its gap achieves every radius strictly below 815471449 / 18014398509481984. At equality, overlapping closed input intervals force a common label along a chain joining two orders. The [independent interval check](margin_table.py) verifies this obstruction. Here b is the smallest integer with half a grid spacing, 2⁻⁽ᵇ⁺¹⁾, strictly below the ceiling.

The [witnesses](margin.txt) give the following decision at 16 fractional bits, changing histories out of 1,024, cuts used and feasibility at the exact ceiling.

```
primary fail 2 30 infeasible
any_changes fail 2 30 infeasible
```

Both witnesses use 30 cuts. Five bits exclude the shared table. This worst-case guarantee does not predict how often aligned rounding changes a code, whether a player sees the change or whether the same table works on future nights.

Run `python -B memory/margin_score.py` and `python -B memory/test_margin_report.py`.

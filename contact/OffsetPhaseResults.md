# Sensitivity to a shared rounding threshold

The [protocol](OffsetPhasePlan.md) varies one threshold across both orders. J counts sites with changes in both stored contrasts out of 73. Passing means J ≥ 37. Fractions measure interval length.

| Evaluator | Material | Order | Minimum J | Maximum J | J at half | Passing fraction | Both orders |
|---|---|---|---:|---:|---:|---:|---:|
| Primary | neural | stamp first | 18 | 39 | 37 | 0.04913583 | 0.04913583 |
| Primary | neural | wash first | 26 | 42 | 41 | 0.23243187 | 0.04913583 |
| Primary | analytic | stamp first | 17 | 42 | 42 | 0.09995407 | 0.09995407 |
| Primary | analytic | wash first | 25 | 45 | 43 | 0.31783112 | 0.09995407 |
| Primary | linear | stamp first | 0 | 0 | 0 | 0.00000000 | 0.00000000 |
| Primary | linear | wash first | 0 | 0 | 0 | 0.00000000 | 0.00000000 |
| Independent | neural | stamp first | 18 | 39 | 37 | 0.04913583 | 0.04913583 |
| Independent | neural | wash first | 26 | 42 | 41 | 0.23243187 | 0.04913583 |
| Independent | analytic | stamp first | 17 | 42 | 42 | 0.09995407 | 0.09995407 |
| Independent | analytic | wash first | 25 | 45 | 43 | 0.31783112 | 0.09995407 |
| Independent | linear | stamp first | 0 | 0 | 0 | 0.00000000 | 0.00000000 |
| Independent | linear | wash first | 0 | 0 | 0 | 0.00000000 | 0.00000000 |

Primary neural evaluation missed the 90% criterion. First failing interval (left included, right excluded) is [0, 556478598825/18014398509481984).

Independent neural evaluation missed the 90% criterion. First failing interval (left included, right excluded) is [0, 556478598825/18014398509481984).

Interval endpoints depend on the evaluated binary64 values. These lengths do not estimate hardware frequencies or visibility. Run `python contact/offset_phase_score.py`.

# A common rounding threshold preserves the ranking

[Plan](DriftOrderCutPlan.md) · [Exact results](drift-order-cut.txt) · [Sweep](drift_order_cut.py) · [Independent replay](test_drift_order_cut.py)

The [table test](DriftOrderRound.md) allowed every input and site to choose its own rounding direction. Here one scalar threshold t applies throughout. For adjacent levels a < x < b choose b only when (x − a)/(b − a) > t. Leave exact inputs unchanged. At t = 0 this rounds up and at t = 1 it rounds down. At t = 1/2 ties round down. The resulting pooled scores equal nearest-even on these inputs, though the rules can disagree on halfway cases.

| Output | Intervals | Minimum | Maximum | Negative intervals |
| --- | ---: | ---: | ---: | ---: |
| Roughness | 2994 | 1.515657e-07 | 1.612877e-07 | 0 |
| Raw normal | 8954 | 3.578602e-09 | 5.334642e-09 | 0 |

All intervals gave strictly positive mean squared drift differences for both minus main. The length of the negative set was zero in both cases. Even allowing one threshold per normal coordinate gave a positive range from 3.508457e-09 to 5.472195e-09.

We start with all upper neighbors and switch each entry once, combining changes at identical exact fractions before reading the score. Intervals include their left boundary and exclude their right boundary except for the last, which includes 1. We count intervals even when the score is unchanged. The independent replay evaluates all four cells directly at every local breakpoint, merges the resulting changes and rechecks the first minimizing and maximizing thresholds. The exact file uses the same integer denominator as the table test.

The comparison covers deterministic thresholds shared across the inspected keys and sites. It leaves other rounding rules, normalization, rendering and generalization open.

[Does normalization remove the ambiguity?](DriftOrderUnit.md) · [Error bounds](DriftOrderError.md)

# How much disagreement can the pre-stamp check tolerate?

[Plan](LinkageTolerancePlan.md) · [Thresholds and orders](linkage-tolerance.txt) · [Calculation](linkage_tolerance.py) · [Checks](test_linkage_tolerance.py)

We allowed the two neural normal codes at two seconds to differ by at most q integer levels each. All links still had to preserve the complete paired depth record. Larger q only adds choices, so we can certify the first reversal by checking a successful assignment and proving an upper bound one level below it.

| Maximum displacement | First q at 3 s | First q at 7 s | First q at 8 s |
| --- | ---: | ---: | ---: |
| 1 cm | 4 | 5 | 5 |
| √2 cm | 3 | 3 | 3 |
| 2 cm | 2 | 3 | 3 |
| Unlimited on this grid | 1 | 2 | 2 |

Even without a distance limit, exact code agreement protected these rankings. A single level of disagreement then allowed the three-second comparison to reverse. At one centimetre a tolerance of three levels still protected all three rankings. These are adversarial acceptance thresholds on deterministic outputs. We did not simulate measurement noise.

The separate optimizers can use different assignments. [Can a single order reverse all three?](LinkageJointCode.md)

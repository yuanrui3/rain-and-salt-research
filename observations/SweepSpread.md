# A possible reversal need not be common under random assignment

Consider a design that shuffles 41 copies of each of the four orders uniformly over the 164 storm pairs. The [extreme assignments](BalancedSweep.md) can make the higher weight correction appear steadier than coarse. Under this specific shuffle the chance it ties or beats coarse on packed squared drift is **at most 3.31%**. The bound can be loose. No storm or new lighting data were sampled.

| Packed squared drift difference × 10⁹ | Mean | Standard deviation | Upper bound on a nonpositive gap |
|---|---:|---:|---:|
| both minus main | 30.864 | 28.040 | 45.22% |
| both minus scaled | 49.447 | 28.823 | 25.37% |
| both minus coarse | 209.065 | 38.652 | 3.31% |

Percentages round upward. The other nine gaps in the [complete table](sweep-spread.txt) are positive for every allowed assignment. A zero in the last column follows from that support check. The probabilities concern random assignment of measurements to a fixed set of inspected synthetic pairs. They say nothing about new storms or real cameras.

## Why the dispersion is calculable

Let each row hold one storm pair's four possible loss differences. Remove row and column means and add the overall mean back to obtain R. Balancing fixes the contribution of both removed effects. Only the residuals can change the total.

For n rows the variance of the assigned mean is the mean of all squared entries of R divided by n − 1. For distinct rows the expected residual product equals the negative of their mean within-column product divided by n − 1. Summing these terms uses the zero column sums. The [calculation](sweep_spread.py) checks the result again on uncentered costs using the joint probabilities for ordered draws without replacement.

For a gap with positive mean μ and variance v, its probability of being nonpositive is at most v/(v + μ²). To see this, subtract μ + v/μ from the gap and square. On the event of interest the square is at least (μ + v/μ)². Dividing the expected square by that threshold gives the stated upper bound. The [plan](SweepSpreadPlan.md) limits this calculation to the specified balanced shuffle.

# No finite run of matching frost bytes certifies permanent agreement in the exact cell

Two surfaces can share a constant forcing, stay fully covered and have a shrinking rime gap at every step. For any positive integer K we can make their frost bytes agree through step K, differ only at K + 1 and agree forever after. We change the common forcing when we change K. This is an exact-arithmetic construction. Three long examples **failed in binary64**.

## One common goal for each pair

Hold signed heat at −2 with zero heat forcing. Both coverage and the frost thickness gate saturate. A half-hour step moves rime one quarter of the way to the fixed goal g. Write q = 3/4. The frost byte rounds (867/4)x to the nearest integer with half ties upward, where x is rime. Put c = 434/867, the threshold between 108 and 109. Choose

    D = 1/1024
    lower start  = c − 5D/4
    higher start = c − D
    t = q^(K+1)
    g = c + (9/8)Dt/(1 − t).

At step n a trajectory starting at c − d has displacement from c equal to

    (g − c)(1 − qⁿ) − d qⁿ.

Both trajectories increase toward g and their gap is (D/4)qⁿ. Since t ≤ 9/16, the goal lies at most 81D/56 above c. Both this distance and the largest initial deficit are less than one code interval, 4/867. All rime values lie between zero and one and only codes 108 and 109 can occur.

At step K the positive term is less than (9/8)Dt, while even the smaller deficit is Dt/q = (4/3)Dt. At K + 1 the positive term equals (9/8)Dt, strictly between Dt and (5/4)Dt. At K + 2 it exceeds (9/8)Dt and the larger deficit is only (15/16)Dt. Monotonicity completes both tails of the claim.

## What survives rounding the state?

The [check](test_quiet_window.py) compared direct rational iteration to the [closed form](quiet_window.py) for K from 1 through 64 and for 128, 256 and 512. All 67 matched. With the starts and goal converted to binary64 before iteration, all 64 shorter tests matched through K + 2. The first tested failure was 128. In all three longer tests the goal rounded to the same binary64 number as c and both bytes stayed at 108 throughout the observation window. We did not locate a first failure among the untested lengths. A [follow-up enumeration](QuietLimit.md) found a first failure at 96 and a later match at 99.

```
exact 67
binary failures 3 128 256 512
goal equals rounded threshold 3 128 256 512
```

Run `python -B inheritance/test_quiet_window.py`. This [planned example](QuietWindowPlan.md) generalizes an [observed return](LiquidReturn.md) within a synthetic model. It rules out a universal stopping rule based only on a finite count of matching bytes in exact arithmetic. Known latent states, margins to thresholds or finite storage may permit other guarantees. We made no claim about a natural weather sequence or human visibility.

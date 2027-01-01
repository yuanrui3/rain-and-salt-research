# The smallest discrepancy between a preview and water that has left

The falling ramp below produces a decreasing provisional surplus. How closely could an irreversible export follow every preview? For this one hour the best possible maximum error is **289/560 mm** if the final amount may change. It doubles to **289/280 mm** if the final amount has to agree. Both bounds are attained by continuous forward water balances. This calculation concerns a constructed ramp and does not estimate a physical soil parameter.

## Lower bounds from two times

Use hours t between 0 and 1, rain rate 25.6 − 22.4t mm/h, intake ceiling 10 mm/h and no initial surface water. Cumulative rain is P(t) = 25.6t − 11.2t² mm. The provisional surplus A = max(0,P−10t) stays nonnegative even before clipping. Its peak is M = 1521/280 mm at p = 39/56. Its final value F is 22/5 mm. The decline D = M−F is 289/280 mm.

Let Y be continuous cumulative export starting at zero. It cannot decrease. For maximum absolute error e we need

    M−e ≤ Y(p) ≤ Y(1) ≤ F+e.

So e ≥ D/2. Requiring Y(1) = F strengthens the lower bound to D. No forecast can remove either inequality.

There is also a capacity lower bound. If cumulative intake J grows at most 10 mm/h, the balance P = J+Y+W at the peak requires surface water W(p) ≥ M−Y(p). A store of capacity B therefore needs Y(p) ≥ M−B. This forces e ≥ D−B in the free-final case. Exact final agreement requires B ≥ D.

## A rule attaining the bounds

Pick a capacity c between zero and D. Let U(t) be the running maximum of A. Define

    Y(t) = max(0,U(t)−c)
    W(t) = max(0,A(t)−Y(t))
    J(t) = P(t)−Y(t)−W(t).

Before the peak, excess first fills the store, then spills. Intake is 10 mm/h throughout. After the peak, export stays at M−c. Surface water supplies the shortfall below 10 until it runs out, then intake follows the falling rain. Thus 0 ≤ W ≤ c, the intake rate lies in [0,10], every quantity is continuous and no water remains on the surface at the end. These formulas use only the past and current values once c has been fixed. Their validity here uses this ramp's shape and excess. They are not a general reservoir update for arbitrary alternating rain and dry periods.

The largest early deficit relative to A is c. During the decline the signed error Y−A increases from −c to D−c. The uniform error is max(c,D−c). For available capacity B choose c = min(B,D/2) to attain max(D/2,D−B). For an exact terminal total choose c = D if B permits. A larger store can use a lower spill threshold. The chosen thresholds were calculated for this example in advance, so no universal calibration is implied.

| Effective capacity in mm | Final export in mm | Final intake in mm | Maximum error in mm |
| --- | --- | --- | --- |
| 0 | 1521/280 | 2511/280 | 289/280 |
| 289/560 | 2753/560 | 5311/560 | 289/560 |
| 289/280 | 22/5 | 10 | 289/280 |

At zero capacity the instantaneous excess is shed. At the free optimum final export is about 4.916 mm. It falls below the illustrative inclusive 5 mm threshold even though the peak preview exceeds it. Agreement with an old preview, consistency of the final amount and agreement with an immediate-loss physical assumption are different objectives.

## If the future is unknown

At t = 1/2 let a second path continue at 14.4 mm/h instead of declining. Its surplus is 5 + (22/5)(t−1/2), reaching 36/5 mm. This is a mathematical fork with an extra knot. Both branches must have identical exported depth at every time through the common prefix when driven by observations alone.

Take c = D. Use the previous rule on both branches until t = 3/4. At the fork they have exported 5−D and stored D. At three quarters the observed rates are 8.8 and 14.4, so the branches can be distinguished without future rates. Continue unchanged for the declining path. On the level path, where the store remains full, release its contents uniformly during the final quarter while continuing to take in 10 mm/h. The export rate is 22/5 + 4D, below the current rain rate. The store drains continuously to zero and total export equals 36/5. On this branch the preview error is at most D, decreasing to zero during release. The declining branch still requires D, so this is jointly optimal for the two specified final targets.

A passive fixed spill threshold alone leaves D in storage on the level path. The second outlet operation is essential to this construction. It uses the horizon and the predeclared two-path family. It does not show that a single observation-only rule can match all possible continuations.

[Exact landmarks](irreversible_hand.py) check the extrema, transfer quantities and observation fork. The continuous bounds follow from the argument above. No engine time step or physical kernel was executed.

## Checks

[Two visits](Choice.md) illustrate the effect on timing. Run `python3 -B export/irreversible_hand.py` and `python3 -B export/test_irreversible.py` from the repository root. The latter checks necessary conditions at three times and the probability bound on a finite grid. Attainability in continuous time follows from the construction.

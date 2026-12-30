# When two contrast readings suffice

The [free-pulse bounds](../heat-gap/README.md) allow the same unknown additive heat input in both histories. Suppose instead that we know the colder branch’s ice thickness after **every** solver step and know the damping factors. We can obtain this sequence by replaying that branch from its known initial heat with the prescribed pulses. The warmer branch starts an unknown distance above it.

**At most two measured thickness contrasts suffice to certify the feasible interval of starting heat gaps.** The same statement holds for a contradiction. These are selected readings from a completed record. We still need the entire cold trace or the information required to regenerate it. This is an exact statement about one scalar in the [discrete synthetic cell](../transition/cell.py).

## An example with two visits

Start the colder branch at heat zero. Allow its warmer partner to start anywhere from 0 to 2 mm of ice equivalent. Give both branches the same two updates, each with additive pulse −0.5 and damping factor 1. Cold thickness reaches 0.5 and then 1 mm.

| Measured thickness contrast at visit 1 | At visit 2 | Feasible starting gap |
|---|---|---|
| 0.5 | Missing | 0.5 to 2 |
| 0.5 | 1 | 1.5 to 2 |
| 0.5 | 0.75 | Exactly 1 |
| 0.5 | 0.25 | Infeasible |

Each of the last row’s two observations is possible alone. The first requires a starting gap of at least 0.5. The second requires a starting gap of 0.25. Together they expose a conflict without identifying which measurement or model assumption was wrong.

## Why the interval calculation works

Let d be the nonnegative gap in signed heat just before a step, q the ice thickness of the colder branch just after it, and c the nonnegative product of damping rate and step duration. Let i denote colder minus warmer thickness after the step. Both branches receive the same pulse. In exact arithmetic,

    i = min(d, q)
    next(d) = (d + c i)/(1+c)
    previous(z) = z + c max(0, z − q).

When q is positive, the colder heat immediately before damping is −q. The warmer heat at that instant is d − q. The solver damps only positive heat, so the warmer thickness equals max(0, q − d). When q is zero, neither branch carries ice. Substitution gives the first formula. The [heat balance](../heat-gap/README.md) gives the second. It is strictly increasing with slopes 1 and 1/(1+c), and the last formula inverts it, including equality at the join.

For an observation interval [a,b], reject a > q or b < 0. Otherwise require d ≥ a, and require d ≤ b only if b < q. Intersect these constraints with the current interval before advancing its endpoints. Skip the intersection for missing observations. One reverse pass recovers all earlier bounds conditional on the whole record. Both ends of the final interval correspond to complete trajectories attaining the respective bounds at every step.

An exact observation below q fixes the previous gap. An exact observation equal to q gives only a lower bound, possibly zero. Every nonempty constraint on a pre-step gap pulls back to an interval of starting gaps. Of their lower endpoints only the largest matters. Of their upper endpoints only the smallest matters. A bound supplied by the starting interval needs no observation. If one observation alone is impossible, its index suffices. Otherwise two bounds also witness any empty intersection. The [one-pass procedure](witnesses.py) keeps the index of each newly active bound because all subsequent updates preserve order. It processes the entire record in linear time with a constant number of scalar registers, excluding the cost of exact arithmetic.

## What cannot be discarded

[One shared parameter](Linked.md) can suffice to make every contrast necessary when the initial gap is fixed and the cold trace varies. If all cold thicknesses instead move monotonically in the same direction with that parameter, two selected readings still suffice under the stated continuity assumptions.

**Missing cold thickness.** Start both examples at heats 0 and 0.8. Let c = 1 twice. Pulses −1 and +1 give a final gap of 0.4. Two zero pulses give 0.2. The initial heats, final cold heat, final thickness contrast and damping all agree. Without the pulses or intermediate cold thickness, those data do not determine the final separation. A measured cold trace with arbitrary common pulses is sufficient provided the trace is feasible. For a zero-duration step it must be unchanged.

**Uncertainty in the cold readings.** With unknown common pulses and even very small uncertainty about the cold trace, [every measured contrast may be necessary](Uncertainty.md) to demonstrate a contradiction. The two-reading result requires exact cold thickness at each step.

**Precision.** For k liquid steps with c = 1 and zero pulses, a starting gap in [0,1] contracts to [0,2⁻ᵏ] when the colder heat starts at zero. A final pulse of −2 freezes both branches. An exact final contrast recovers the starting gap, but an observation interval [0,2⁻ᵏ] leaves the entire starting interval possible. This inverse can amplify small errors.

**Additional physics.** No claim here covers branch-specific forcing, uncertain cold readings, rime, visual material differences or a safety judgment. Having only the final cold reading is different from knowing all per-step values.

## Verification

The [design](Plan.md) preceded checks on invented inputs. The two-index result was a follow-up. An [independent calculation](test_cold.py) splits affine warmer trajectories at phase boundaries and clips each piece by the observations. Of 1,228 constructed cases, 492 were feasible. In 442 of those, at least one visit had a strictly narrower interval than with free pulses. These counts describe the test suite. They give no estimate of frequency in weather data. Repeating the independent calculation with just the selected contrasts preserved all starting intervals and infeasibility decisions.

In a separate freeze–thaw check we initially expected a final contrast of 1 to be possible. Both calculations rejected it. Direct replay limits the final contrast to 5/6. We kept the negative case and checked a feasible contrast of 3/4.

Run `python -B known-heat/test_cold.py` from the repository root. The [forward and inverse code](cold.py) uses rational arithmetic.

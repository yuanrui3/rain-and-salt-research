# The action kept its direction while the weather comparison reversed

**On 18 synthetic nights a coarser replay changed which weather history benefited more from idling with automatic defrost.** Across all 512 nights, changing the time step never changed whether idling left less frost than parking for either weather order. The reversal occurred in the comparison between orders.

## What does a positive interaction mean?

For each weather order subtract parked frost from frost after 180 seconds of idling with automatic defrost. Call the result W after rain then cold and C after cold then rain. The interaction is W − C.

Suppose W is −0.25 and C is −0.50. Both idle endpoints have less frost than their parked counterparts. The interaction is positive because the reduction is smaller after rain first. A positive interaction alone would also be compatible with two increases. We checked the actual signs to distinguish these cases.

At each of the three time steps the rain-first branch ended with less frost under idling on all 512 nights. The cold-first branch ended with less frost on 497 nights and exactly the same frost on 15. No idle endpoint had more frost than its parked counterpart. The comparison uses the parked endpoint after the same elapsed time. It does not measure change since arrival.

## When did the order change?

We kept the [original interaction classes](Plan.md). A two-second interaction is resolved if its magnitude exceeds both 10⁻¹² and the magnitude of its discrepancy with the ten-second replay. This rule guarantees agreement in mathematical sign between those two steps for resolved interactions. It says nothing about the 60-second replay.

The table counts negative and positive interactions directly in each replay. No interaction fell inside the ±10⁻¹² zero band. Each cell lists negative / positive counts.

| Reference class | Nights | 2 seconds | 10 seconds | 60 seconds |
|---|---:|---:|---:|---:|
| Positive | 486 | 0 / 486 | 0 / 486 | 18 / 468 |
| Negative | 22 | 22 / 0 | 22 / 0 | 22 / 0 |
| Unresolved | 4 | 2 / 2 | 4 / 0 | 4 / 0 |

The 18 reversals occurred among the 486 positive interactions. None of the 22 negatives reversed. The four unresolved nights remain separate. The simulator used the indicated step throughout each history. The exports cannot locate the timing error within the weather history or the action interval.

## Why some negative effects were unresolved

We applied the same step-sensitivity rule separately to W and C. Among the 486 positive interactions, both effects were resolved negative on 431 nights. On the other 55 the rain-first effect remained negative, but its magnitude at ten seconds reached at least twice its two-second magnitude. For a negative pair this makes the discrepancy at least as large as the finer magnitude. A stable sign can fail this magnitude check.

Among the 22 negative interactions, seven had two resolved negative effects. The other 15 had equal idle and parked frost after cold first. All four unresolved interactions had two resolved negative effects. Those two labels answer different questions.

## Evidence and limits

[First design](DirectionPlan.md) · [Action directions](direction.txt) · [Follow-up design](DirectionFollowup.md) · [Interaction signs](order-sign.txt)

We specified the 60-second interaction comparison after finding that individual action directions never changed. Both analyses use the same training nights. They compare numerical resolutions in one simulator and cannot establish the effect of the heater alone or the behavior of a real windshield.

Run from the repository root with NumPy and assertions enabled. The checks group differences both ways, use rational arithmetic on exported decimals and compare every count.

    python -B interaction/test_direction.py
    python -B interaction/direction.py
    python -B interaction/check_direction.py
    python -B interaction/order_sign.py
    python -B interaction/check_direction_text.py

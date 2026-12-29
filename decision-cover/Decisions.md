# How much of the state does a decision need?

A single saved symbol can preserve a useful decision rule even if no single plausible state supports that rule. The distinction depends on which states a decoder may restore. This [constructed example](Scope.md) studies decisions under an issued forecast. The [pond storage experiment](../forecast-branch/Results.md) instead measures material mismatches once the forcing is supplied.

Suppose a safe action pays zero and a risky action pays +1 on success and −1 on failure. The decoder learns which forecast was issued before choosing an action. It never sees the future event in advance. Expected gains over safety follow from twice the success probability minus one.

| State | Success in three events | Forecast A (1,7,4)/12 | Forecast B (4,7,1)/12 |
|---|---|---:|---:|
| Low | 1,0,0 | −5/6 | −1/3 |
| High | 1,1,0 | 1/3 | 5/6 |

With one symbol the decoder cannot distinguish low from high. Choosing safety for A and risk for B loses at most **1/3** relative to knowing the state. For A, choosing risk instead could lose 5/6. The reverse holds for B. If the decoder must restore one state independently of the forecast and act optimally there, it always chooses safety or always chooses risk. Either rule loses **5/6** in the worst case. Two symbols suffice for zero regret.

This difference vanishes if we also allow an intermediate state with conditional success probabilities (1,1/2,0). Its gains are −1/4 and 1/4. Restoring it implements the desired rule. If the intermediate state is also a possible input, preserving every exact optimal decision now takes three symbols because all three action patterns differ.

## When randomization is allowed

For A, taking risk with probability p gives regrets 5p/6 and (1−p)/3 at the two states. Equalizing gives p = 2/7. For B, the optimal probability is 5/7. The worst expected regret is **5/21**. Drawing one restored state from a lottery independent of the forecast forces a common probability. The worst regret becomes 5 max(p,1−p)/6, minimized at p = 1/2 with value **5/12**. If the decoder can sample its representative conditional on the forecast, it can implement both probabilities separately. All expectations average the random action before taking the worst case over states and forecasts. No guarantee on a single random draw follows.

A [separate timing example](Delay.md) considers what happens when a forecast and a delay rate are both known, but their dependence is uncertain.

A [forecast summary example](Response.md) instead compresses the forecast itself. The information required depends on whether the decoder must choose an action or recover a probability.

## Checking the minimum

For ordered states assume every column of expected gains increases weakly. At tolerance e, a risky choice is acceptable where gain is at least −e. Safety is acceptable where gain is at most e. For a fixed action table, intersecting these sets across forecasts gives an interval. A block admits some table unless one column goes from strictly below −e to strictly above e. When a representative is required, test only the action tables induced by admissible states, breaking zero-gain ties toward safety.

Cover the first remaining state with an admissible table extending as far right as possible. This can replace the table covering that state in an optimum without losing any later coverage. Repeating proves minimality even when assignments need not be contiguous. Without ordering, a single column with gains 2, −2, 2 allows the risky action on the first and last states but excludes the middle at zero regret.

Run `python ordered.py` and `python lottery.py` in this directory. Direct enumeration agreed with the interval algorithm for 3,675 matrix and tolerance combinations under each deterministic rule. The lottery calculation checks all vertices using rational arithmetic. These small examples establish no empirical advantage of a learned model. A symbol count also excludes the cost of storing and executing the decoder.

# A fixed photo decision may need much less information than runoff

The [forecast bound](Width.md) concerns predicting a numerical value for every starting soil state. A planner with a fixed observation rule may only need to decide whether a route is worth taking.

Suppose a particular route needs at least some minimum terminal soil moisture and at most some maximum cumulative runoff. Both quantities are nondecreasing in starting soil excess x. For soil this follows from composition of increasing or flat maps. At each hour, runoff is P − min(P,10,C−x), which cannot decrease when the entering stock increases. The sum has the same property. These functions are continuous.

Thus, for one weather history and one prescribed stop, a minimum-moisture condition accepts an upper interval of x and a maximum-runoff condition accepts a lower interval. Their intersection is a closed interval, possibly empty. Its two endpoints and an empty-case convention preserve the exact binary decision. We make no continuity claim for the encoder at changes of feasibility. Changing the stop, thresholds or objective may require a different summary.

## Why averaging weather can still give the wrong recommendation

Use one hour and require terminal excess at least r(C−1) and runoff at most 1 mm. This arbitrarily chosen proxy lets us check the arithmetic. It is not a biological threshold or a rule for safe access. The return bound is 90 minutes, before sunset at minute 120. A successful photograph pays +1, an unsuccessful one −1 and home zero. Home wins ties.

For input P between zero and 10 mm, the successful interval is

    C−1−P ≤ x ≤ C+1−P,

intersected with [0,C]. Start at C−8. Only inputs from 7 through 9 mm succeed. Each issue contains two possible future inputs. The first has probability 3/4, the second 1/4.

| Inputs in mm | Mean input | Success probability | Expected trip payoff | Preferred action |
|---|---:|---:|---:|---|
| 8, 2 | 6.5 | 3/4 | +1/2 | Trip |
| 6, 8 | 6.5 | 1/4 | −1/2 | Home |

A policy given the same mean, the same weights and no other distinguishing information must use the same probability of taking the trip on both issues. Its mean payoff is zero when issues are equally frequent. The policy using the two weighted intervals achieves 1/4. This assumes the issue probabilities describe the actual conditional weather distribution. No action is chosen after the weather occurs.

These are constructed cases. They illustrate why evaluating the decision separately from physical error is useful. No fitted model, actual observation or operating speed is being compared.

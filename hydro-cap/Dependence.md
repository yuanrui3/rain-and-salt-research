# Correct hourly forecasts can support opposite decisions

Two hypothetical issues give exactly the same distribution of precipitation at each hour. Under one, a photograph succeeds with certainty. Under the other, it always fails. The difference lies entirely in **which hours belong to the same weather trajectory**. This is a constructed [two-hour decision](DependencePlan.md), with a known initial stock and a deliberately simple rule for success.

## Which sequences work?

In the [warm land model](Plan.md) let C = 59.4 mm, r = exp(−1/48) and X = C−8. The start is compatible with a completed warm update since X < rC. It is a stipulated stock. The normal weather initialization has a separate limit. In each hour 0 and 8 mm are equally likely. The decision requires terminal soil excess at least r(C−2) and runoff at most 1 mm. With the photo at minute 120 and return by minute 150, the strict sunset deadline at minute 180 is satisfied.

Let W be excess before the final recharge, so final excess is rW. The 10 mm intake ceiling never binds. The first hour cannot overflow.

| Input sequence in mm | W in mm | Total surface runoff in mm | Success |
|---|---|---|---|
| 0, 0 | rX | 0 | No, too dry |
| 0, 8 | rX + 8 | 0 | Yes |
| 8, 0 | rC | 0 | Yes |
| 8, 8 | C | 8 − (1−r)C | No, too much runoff |

The inequalities follow from 0 < (1−r)X < (1−r)C < 2. Thus only the two mixed sequences work. No probability has been estimated from player behavior or weather records.

## From a joint law to a choice

Write q for the probability of two wet hours. The two marginal restrictions force the table's probabilities in order to be q, 1/2−q, 1/2−q, q, with 0 ≤ q ≤ 1/2. Success has probability 1−2q and a trip's expected payoff is 1−4q. Home pays zero and wins ties.

| Coupling | q | Expected payoff for a trip | Preferred action |
|---|---:|---:|---|
| Alternating | 0 | +1 | Trip |
| Independent | 1/4 | 0 | Home |
| Persistent | 1/2 | −1 | Home |

Without dependence information, the guaranteed payoff of a policy that chooses the trip with probability t is −t. Home uniquely maximizes this guarantee. A different goal, minimizing the worst loss relative to an informed planner, gives worst regret max(t,1−t), minimized at t = 1/2. These are distinct decision criteria. Assuming independence selects home and can cost a full payoff unit under alternating weather.

## What verification detects

At either hour the predicted distribution puts half its mass on each endpoint. Thus the hourly Brier score for any event threshold in (0,8] is 1/4 and the hourly continuous ranked probability score (CRPS) is 2 mm for either possible observation, for every coupling. Neither diagnostic can reveal the decision error.

The two-hour depth has masses q, 1−2q and q at 0, 8 and 16 mm. If the forecast uses p instead of the true q, the two cumulative distribution functions differ by p−q on [0,8) and q−p on [8,16). Integrating the squared difference gives **16(p−q)² mm**. This is the conditional expected excess CRPS over using q. Indeed, at each depth threshold, subtracting the expected squared error of the true cumulative probability from that of the prediction leaves the squared difference of the probabilities.

The lost expected payoff is zero for the same choice and |1−4q| otherwise. When actions differ, 1/4 lies between p and q. Therefore the squared regret is at most the expected excess total-depth CRPS divided by 1 mm. Equality occurs when p = 1/4 and q < 1/4. A single observed score cannot stand in for this conditional expectation. The [arithmetic checks](check_dependence.py) use rational examples including the equality and tie cases.

Here the two-hour total identifies success because both mixed sequences succeed. Different thresholds, more hours or other supports can invalidate that property. The result shows a specific failure of hourly-only verification. It does not justify replacing the trajectory with its total in general.

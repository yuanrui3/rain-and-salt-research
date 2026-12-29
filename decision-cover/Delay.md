# When knowing the chance of delay is not enough

A forecast and a delay rate can both be correct while their dependence remains unknown. In the first example below, that missing information changes which action is best. In the second, ignoring a shared delay makes the ranking appear uncertain even though one action always has the higher expected payoff.

This [constructed check](DelayPlan.md) changes the information available in the [earlier decision example](Decisions.md). The choice precedes both the state and the delay. All options are feasible. The comparison is with a decision maker who knows the joint probabilities but never sees the realization before choosing.

## The same marginals can support either choice

There are two possible states. State 1 has probability 3/5. A delay occurs with probability 2/5. The fallback always pays zero.

| State | A prompt | A delayed | B prompt | B delayed |
|---|---:|---:|---:|---:|
| 1 | +1 | −1 | +1 | +1 |
| 2 | −1 | +1 | −1 | −1 |

Let x be the probability of state 2 **and** a delay. Any x between 0 and 2/5 is possible. A succeeds with probability 1/5 + 2x. B succeeds with probability 3/5. Their expected payoff difference therefore ranges from −4/5 to +4/5. Assuming independence fixes x at 4/25, giving A success probability 13/25 and favoring B. The same delay rate concentrated in state 2 makes A succeed every time.

Regret is the best expected payoff under a joint distribution minus the chosen expected payoff under that same distribution. Choosing either A or B always has worst regret 4/5. The fallback has worst regret 1. Since B strictly dominates the fallback in expectation, a randomized rule need only choose between A and B. Taking A with probability r gives worst regret (4/5) max(r, 1−r), attained at an endpoint. Equal mixing minimizes this at 2/5. This guarantee averages over the random draw.

## Separate ranges can overstate the uncertainty

Now take five equally probable states with the same delay rate. In the first two, both actions succeed only when prompt. In the other three, A always succeeds and B fails only in state 3. Delay is shared across the two options within a realization.

A has expected payoff between 1/5 and 1. B has expected payoff between −1/5 and 3/5. Subtracting the two ranges gives −2/5 to 6/5. That calculation pairs incompatible allocations of delays. The two actions differ only in state 3, where A gains two units. **The actual expected difference is always 2/5.**

## Computing sharp bounds

Let pᵢ be the state probability and xᵢ the mass of delayed occurrences of that state. We require 0 ≤ xᵢ ≤ pᵢ and Σxᵢ = q, the overall chance of delay. Start with the expected difference if every occurrence were prompt. In each state let dᵢ be the delayed payoff difference minus the prompt difference. Add Σxᵢdᵢ to the starting value.

For the lower bound, assign delay mass first to the smallest dᵢ until the available mass is exhausted. If any positive mass sits on a larger coefficient while a smaller one has space, moving mass there decreases the result. Reversing the order gives the upper bound. Both allocations are feasible. Worst regret follows by taking the largest upper bound for an alternative minus the designated action, including that action itself.

Run `python delay.py` for the [exact results](delay.txt) and `python test_delay.py` for independent checks. The test enumerates vertices because two partially filled states could exchange a small amount of mass in either direction, so such a point cannot be a vertex. Over 20,480 combinations of payoff tables and delay probabilities, the sorted bounds and their witnesses agreed with enumeration. The result relies on the common delay assumption. Route-specific delay mechanisms require a different joint model.

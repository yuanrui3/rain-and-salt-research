# How close to one must the common exposure gain be?

A change of **less than 0.01%** can let two opposing weather histories produce the same seven saved bytes. Both histories use exactly the same gain. The change moves a rounding boundary relative to the two sets of possible readings.

We returned to the five sampled times of the [timing comparison](RankTime.md). Each candidate supplies all its readings at one time. We kept the first [seven-position design](RankRepair.md), 96 candidates per history, 1% independent brightness errors and linear half-up rounding. Gain is one scalar multiplying every brightness before rounding. No exposure was estimated from data.

| Allowed times | Closest gain deviation, ppm | At the boundary? | Direction | First example, AB and BA times in seconds |
|---|---:|---|---|---|
| Both 120 s | 620.318980 | Match | Brighter | 120 and 120 |
| Same sampled time | 83.926057 | No match | Dimmer | 225 and 225 |
| Independently selected sampled times | 83.926057 | No match | Dimmer | 15 and 225 |

A part per million (ppm) is one millionth of unit gain. At the exact lower-gain boundary, the seven-byte record still separates all candidates. Gains arbitrarily close on the dimmer side allow a match. The decimals in the table are rounded. See the [exact fractions, example gains and common byte vectors](rank-gain.txt).

## Why the direction matters

Each attainable code endpoint increases by one when 255 times the scaled brightness reaches a half integer. The new value applies at the threshold itself. Searching upward from gain one includes the new code at equality. Searching downward does not. The [event calculation](rank_gain.py) visits constant-code cells by distance from one, updating simultaneous changes together.

The [independent check](rank_gain_check.py) inverts the rounding cells. Write [a,b] and [c,d] for two positive brightness intervals before applying gain. Both can give byte v exactly for the following gains, provided the lower bound is below the upper.

    (2v−1)/(510 min(b,d)) ≤ gain < (2v+1)/(510 max(a,c))

Take the union over v for each reading and intersect across readings. All first matches lie strictly inside the independently checked range from 0.999 to 1.001. The [check report](rank-gain-check.txt) also identifies the first changes to any code bounds, which need not change the decision. A gain of 0.99 admitted 626 overlapping candidate pairs with independent times. At 1.01 the number was 972. No count is a probability.

See the [plan](RankGainPlan.md). The [next question](RankBudget.md) is whether saving different positions can restore the decision. This finite timing study does not extend the [continuous-time result](RankContinuum.md) to uncertain gain.

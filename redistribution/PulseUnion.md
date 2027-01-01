# Filling a gap can make a bad trip look certain

A forecast member can give two separated ranges of acceptable corrections. Storing just the first and last acceptable values discards the failure between them. A [three-hour construction](PulseUnionBridgePlan.md) shows how that shortcut changes which trip to take. All inputs are invented. There are no observations of mushrooms or player behavior.

## Water calculation

Use a shared correction b in [−2,2] mm for the two sites. With the [fixed total](NormalizedPulse.md) of 16 mm and the starting stock of 43 mm, even complete intake would remain below 59.4 mm. Rain (8,8,0) always succeeds. At hourly retention r the terminal excess is at least 59r³ and runoff is zero. Rain (0,16,0) always fails because 6 mm spills. For the split case, clip (−b,16,b) and rescale. The middle depth is 256/(16+|b|), so the 5 mm runoff limit requires |b| ≥ 16/15. Whenever that holds the outer pulse supplies at least 1 mm. The terminal excess is then at least 44r³ + 10r², even if the outer pulse comes first.

Both lower bounds exceed 50 mm for r = 50/51 or exp(−1/48). Substitute the smaller bound 1 − t + t²/2 − t³/6 with t = 1/48. The next alternating term also puts the exponential below 50/51. Thus the gap is open and its two endpoints are genuine successes for both retentions.

## Consequence at issue

Success pays +1, failure −1 and home 0. Both trips return before sunset. Members 1 and 2 have the split response on A, member 3 always fails there. B succeeds on members 1 and 3. The weights are 3/8, 3/8 and 1/4.

| Correction | Success probability A | Success probability B | Score A | Score B | Choice |
| --- | --- | --- | --- | --- | --- |
| Inside the gap including zero | 0 | 5/8 | −1 | 1/4 | B |
| At either boundary or farther out | 3/4 | 5/8 | 1/2 | 1/4 | A |
| Gap filled, at every correction | 3/4 | 5/8 | 1/2 | 1/4 | A |

Holding the nominal recommendation B fixed costs at most 1/4 against a challenger with knowledge of the correction. Filling the gap instead recommends A and predicts no possible regret. Its actual loss at issue is 5/4. This is a loss in the constructed utility units. The failure comes from changing the success set before computing the expectation.

## Moving the member weights

In the outer ranges the member advantages A minus B are (0,2,−2). Inside the gap none is larger. To maximize the gain, transfer mass from member 3 to 2, then 1 to 2, with total transferred at most the total variation radius η. The maximum is the least of 1/4 + 4η, 3/4 + 2η and 2. Home instead gains at most min(1, 2η − 1/4), because member 2 alone starts with mass 3/8 and makes B fail. Thus the A contrast gives the worst regret throughout. Each comparison uses the same weights on both sides.

## Exact calculation for arbitrary interval lists

[Coalesce](pulse_union.py) all overlapping or touching closed intervals separately for each visit and member. Never join across a gap. In an endpoint sweep add starts, score the point, remove ends and score the open gap to the right when it exists. A member contributes one two-bit label and its original weight. An empty success set contributes failures. A zero-weight member remains outside the permitted probability support. Sorting K fragments and tracking N members costs O(K log(K+1) + N) arithmetic operations and O(K + N) storage, excluding rational bit costs and hydrologic inversion.

The [independent oracle](test_pulse_union.py) checks direct membership on every original endpoint, representative midpoint and zero. For small rational tests it enumerates probabilities with the common denominator of weights and radius. This suffices for each linear contrast. Transfer mass from lowest available values to a highest supported value until the radius or useful donors run out. All transfer sizes are multiples of the grid step. At a tie the same maximum also tests priority against the issued choice. The [bridge test](test_union_bridge.py) separately constructs physical intervals from the rain series and compares the shifted midpoint example. The [scalar arithmetic](union_hand.py) checks retention bounds and transfer corners. No empirical reliability or benefit for a learned model follows.

## Reproduction

Run each of the following from the repository root with Python 3.10 or newer. Leave assertions enabled. The [choice comparison](PulseRegret.md) uses the same two visits.

* `python3 -B redistribution/union_hand.py`
* `python3 -B redistribution/test_pulse_union.py`
* `python3 -B redistribution/test_union_bridge.py`
* `python3 -B redistribution/test_union_regret.py`

# What must a forecast retain to preserve a choice?

A forecast can lose nearly all its probability detail and still give the right choice for a particular family of questions. Even the mean, variance and both extremes together can lose the wrong detail.

Consider the [constructed grid](ResponsePlan.md) with input x from 0 to 10. The response is 10 − |x − 7|. A pays +1 if the response exceeds a threshold and −1 otherwise. B pays the opposite. Staying home pays zero and wins a tie. All members of a forecast have equal weight.

## Same moments, opposite actions

At threshold 7 the event occurs at inputs 5 through 9 inclusive. The two forecasts are equally likely.

| Forecast | Input multiplicities | Positive members | Expected payoff of A | Best action |
|---|---|---|---|---|
| I | One 0, twenty 4s, five 9s, one 10 | 5 of 27 | −17/27 | B |
| II | Three 0s, twenty-one 5s, three 10s | 21 of 27 | 15/27 | A |

Both have mean 5, population variance 50/9 and extremes 0 and 10. Using the whole forecast yields expected payoff 16/27. A rule seeing only those four summaries must use the same action distribution for both forecasts. Its best payoff is 1/27 by choosing B. Randomization cannot exceed the best fixed action here. Plugging the mean into the response selects A and earns −1/27.

## A smaller sufficient summary

Sort the **responses** from low to high. Call the two middle values L and H, repeating the middle value for odd sizes. For any integer threshold t in 0 through 10, the optimal choice is

* A for t < L, since strictly more than half the responses exceed t.
* Home for L ≤ t < H, since exactly half exceed t.
* B for t ≥ H, since fewer than half exceed t.

The number of A choices recovers L and the number of A or home choices recovers H. Thus distinct middle pairs require distinct codes to answer every such choice query. Averaging the middle two is unsafe. Pairs (4,6) and (5,5) both average 5, but at threshold 4 only the first gives a tie.

Exact probabilities ask more. The drop in the positive count when the threshold changes from t−1 to t gives the multiplicity of response t. All eight attainable response values from 3 through 10 are covered. For a known forecast size, the count vector and response histogram determine each other.

| Members | Input multisets | Response histograms | Count vectors | Choice vectors |
|---|---|---|---|---|
| 5 | 3,003 | 792 | 792 | 8 |
| 6 | 8,008 | 1,716 | 1,716 | 36 |

The first two counts choose multisets of the stated size from eleven and eight values respectively. Every middle pair is attainable for six members by repeating each entry three times. Five members allow only equal pairs. Hence the minimum fixed lengths for choices alone are three and six bits, respectively. These counts exclude the shared rule and any storage for other queries.

[Enumeration](response.py) matched input interval counts, response histograms and direct evaluations on every row. An [independent check](test_response.py) accumulates multiplicities by input value. See the [output](response.txt).

## When two inputs share a member

Let each input be 0 or 7 with equal probability. Ask whether the two responses sum to more than 13. Pairing equal values gives probability 1/2. Pairing opposite values gives zero because both sums equal 13. Even complete marginal histograms lose the pairing. The scalar result applies only to the specified payoffs, threshold family and information available before choosing. It says nothing about learned forecast quality or the frequency of such cases in nature.

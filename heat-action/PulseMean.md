# An average of one mistake can coexist with 176 in the worst case

For the [binary pulse example](PulseMenu.md), an encoder with **88 possible messages** can average at most one wrong timestamp out of 541 under either of two timing laws. With 87 messages it cannot. Yet even with 88, some input and action still produce at least 176 mistakes. This gap depends on how the experiment chooses the action and scores the prediction.

Both [sampling laws](PulseMeanPlan.md) draw threshold time q independently of pulse time t on the same two-millisecond interval. They do not sample heat uniformly. The encoder sees q through the invertible initial heat function. The decoder knows t. Each observation is scored by exact equality of the canonical symbol.

## Why a scalar median solves a sequence problem

The warm sequence occurs if q ≥ t. Otherwise the cold sequence occurs. At each of their 351 disagreements, choosing the more frequent symbol given a message and t minimizes the expected mistake count. All disagreements have the same branch probabilities, so one majority decision solves them together. Given any group of q values sharing a message, comparing a median of that group with t implements this decision, up to ties. This argument permits arbitrary decoder outputs.

## Two independent uniform times

Rescale the interval to [0,1]. For input x and decoded median m, a uniform pulse lands between them with probability |x − m|. That is the probability of predicting the wrong branch. A message used on a measurable set of length p contributes at least p²/4 to this probability before conditioning on the message. Indeed, at most 2r of its length lies within distance r of m. Integrating the remaining lower bound p − 2r from 0 to p/2 gives p²/4.

Summing over K messages gives at least 1/(4K) by the sum-of-squares inequality. Equal intervals with center representatives attain it. The optimal expected number of wrong timestamps is **351/(4K)**. The proof uses the same two sequences as the finite menu because the full interval was certified.

## Uniform menu choices and uniform boundary inputs

Let N be the number of choices and M = N + 1 the number of possible boundary inputs. Number the boundaries from 0 through N. Two boundaries i and j have exactly |i − j| menu centers between them. A group of s distinct indices incurs a minimum total distance to its median of floor(s²/4) or greater. Pair its outermost indices, then the next two inward, and continue. Each pair contributes at least its separation. Consecutive indices attain all these bounds at once.

The successive increments of floor(s²/4) are nondecreasing. Moving one index from a larger group to a smaller one until sizes differ by at most one cannot raise the sum of the lower bounds. Consecutive blocks of these sizes attain that sum. Write M = aK + b with 0 ≤ b < K. The optimal expectation is

    351 [(K − b) floor(a²/4) + b floor((a+1)²/4)] / (NM).

For fixed K the difference from the continuous optimum in absolute value is at most

    351/(4KN) + 351K/(4NM).

Indeed, the balanced sum of squared sizes exceeds M²/K by b(K − b)/K ≤ K/4. Rounding down the quarter squares removes at most K/4 in total because each odd size loses one quarter. The bound follows after normalization.

## Checks and scope

For N = 2,000, 88 messages first bring the mean to one or below. Exact prediction still needs 2,001 messages. The [calculation](pulse_mean.py) checked all 35 smaller cases with N from 1 to 7 and K from 1 to N + 1 by enumerating unrestricted partitions and separately optimizing interval partitions. Both counted votes directly. The [exact fractions](pulse-mean.txt) also use rational integration for the proposed continuous encoder.

This is a conditional result about an invented discontinuity. No player distribution, image quality or storage overhead was measured. The medians and the two sequences are shared decoder knowledge.

[A binned clock](PulseClock.md) tests what happens when the decoder receives only a time interval.

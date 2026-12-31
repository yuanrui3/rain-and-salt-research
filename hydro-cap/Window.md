# Opposite choices with the same rainfall distribution at every time window

Suppose forecast verification checks the distribution of rainfall over every single hour, every two-hour block, each three-hour block and the entire four-hour outing. Even perfect agreement on all ten distributions leaves room for **opposite optimal choices**. In this binary example, one additional probability suffices to settle the difference.

The claim concerns separate distributions, even if evaluated against the same observed weather. The *joint* distribution of the four one-hour amounts already contains the full trajectories. The [construction](WindowPlan.md) uses synthetic probabilities, a fixed warm cell and a threshold selected to expose a difference in timing.

## Two forecasts

Write 1 for an hour with 8 mm of input and 0 for a dry hour, in chronological order. Each column below represents seven equally weighted trajectories.

| Number of copies | Forecast A | Forecast B |
|---:|---|---|
| 1 | 0100 | 0010 |
| 1 | 1101 | 1011 |
| 1 | 1010 | 1100 |
| 1 | 0011 | 0101 |
| 3 | 0001 | 0001 |

On a word x, the difference in probability A minus B is

    (−1)^(x₁+x₄) (x₂−x₃) / 7.

Every proper contiguous block omits an outside bit. Summing over that bit cancels the difference, even for the distribution of the entire ordered subword. For the full block, swapping the middle bits preserves the total and reverses the sign. Hence even a perfect score for the distribution of each separate accumulation cannot distinguish the forecasts. Every pair of hours also has identical joint probabilities, including the nonadjacent pair of endpoints.

## How the land distinguishes them

Use the [warm update](Plan.md), with C = 59.4 mm, X = C−8 and retention r = exp(−1/48). Write W for the fourth hour's excess just before recharge. With exactly one wet hour i, capacity is never exceeded because the initial deficit is 8 mm and the dry hours only increase it. Thus

    Wᵢ = r³X + 8 r^(4−i).

The deficit C−Wᵢ is about 3.441 mm for i = 2 and 3.279 mm for i = 3. Require terminal excess at least r(W₂+W₃)/2. Only a single wet hour in position three or four clears this cutoff among the one-wet-hour cases. An entirely dry history also fails.

At least two wet hours supply at least 16 mm. By hour four the available capacity for that input is at most the initial 8 mm plus three recharge increments of at most (1−r)C. Runoff is therefore at least 8−3(1−r)C > 4 mm. That exceeds the 1 mm allowance. The only successes are 0010 and 0001.

With the same feasible return, trip payoff +1 for success and −1 for failure and zero for staying home, A gives success probability 3/7 and trip value −1/7. B gives 4/7 and +1/7. The informed choices are home and trip respectively. A deterministic planner using only the ten distributions loses 1/7 in one case. If it trips with probability t, its two regrets are t/7 and (1−t)/7. Randomization can reduce the worst loss to 1/14. This is a bound on access to information, with no fitted planner or observation of real outings.

## Which joint probabilities are missing?

For n binary hours let M(S) denote the probability of all hours in a subset S being wet. These coordinates including M(empty) = 1 determine the law by inclusion and exclusion. For a block I let N be its number of wet hours. The expectation of the binomial coefficient choose(N,k) sums M(S) over the k-element subsets of I. The expectations for all k determine the count distribution by a triangular system.

Subtract the same sum with each endpoint removed, then add back the sum with both endpoints removed. For k at least two this leaves the sum of M(S) over k-element subsets whose span is exactly I. Conversely adding all such sums inside a block and the individual wet probabilities recovers the block statistics. The groups of coordinates are disjoint, so these constraints are independent. A block of length L at least two contributes L−1 sums, for k = 2 through L. Including normalization and the n singletons, the rank is

    1 + n + sum over L = 2,…,n of (n−L+1)(L−1) = 1 + n + choose(n+1,3).

Subtract this rank from 2ⁿ for the dimension of the unconstrained kernel. Small perturbations in that kernel preserve probabilities around any strictly positive law. A particular law on the boundary can have less freedom. Up to three hours the dimension is zero. At four it is one. The unresolved sum is M({1,2,4}) + M({1,3,4}). Recording **either triple** in addition to all window distributions suffices at this horizon.

## Why the shared three copies are sharp

Any two four-hour laws with identical window distributions differ by a scalar multiple of the signed pattern above, since the kernel has dimension one. Orient them so B gives the larger success probability. Let h be their probability difference on 0010. The eight distinct atoms of the pattern carry four positive and four negative differences of magnitude h. After removing their common mass, each law has mass 4h left. A has no successes in its remainder. If p is A's success probability, then p ≤ 1−4h and B's is p+h.

For expected trip payoffs at most −v and at least +v, with v positive, we need h ≥ v and p+h ≥ (1+v)/2. But p+h ≤ 1−3h ≤ 1−3v. Hence v ≤ 1/7, attained in the table. The margin concerns this one binary threshold decision. It is not a universal bound on the value of weather data.

[Exact checks](check_window.py) compare the distributions, the decision margins and the rank at small horizons. The result relies on a known starting state and on complete one-hour input totals. Instantaneous rain rates and partially observed hours require a separate conversion.

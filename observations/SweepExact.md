# Seven apparent maxima came from rounding

In one comparison the exact count of attainable extremes changed. For **raw frost, higher weight versus scaled, squared drift**, seven of the 48 balanced count tables attained the unconstrained maximum after rounding the loss differences. None attained it when we optimized the same binary64 values exactly. This corrects our initial expectation that all the counts would agree.

The seven cases each missed the unrounded maximum by about 2.561 × 10⁻²⁵ in mean squared light units. The rounding unit is 10⁻²¹. These tiny gaps concern equality with an optimum. **No endpoint changed its sign classification** across 12 comparisons, 48 tables and two ends. All packed squared drift conclusions about attaining the extremes survived.

## Why a count can increase

For each pair, a minimum order stays a minimum under monotone rounding, even when other orders join it. The same holds for maxima. A count table attains the independent maximum precisely when each row can receive a maximizing order. Every formerly feasible assignment remains feasible. Additional ties can make new assignments possible.

The [exact table](sweep-exact.txt) counts all four-way ties and both types of extremes. For packed squared drift against main, 104 rows were flat before rounding and 105 afterward. The [separate quota check](sweep-rounding-check.txt) finds all newly attainable ends, including changes that a count of four-way ties could miss. Each shortfall is an exact fraction relative to the archived binary inputs.

## Independent checks

We lifted the paired costs to a common power-of-two denominator, solved the quota problem with [certified assignments](sweep_exact.py) and separately checked whether the row extremizers could fill the quotas. A [dynamic program](sweep_replay.py) independently recovered the results by storing both extrema for each reachable vector of four counts after each row. Neither algorithm changed an assignment to improve a different comparison.

A first check incorrectly required all endpoint counts to match. It failed on the raw scaled maximum. We retained that disagreement and checked the inclusion of the actual sets of attaining tables under rounding. See the [plan](SweepExactPlan.md) and [numerical replay](SweepReplay.md). Exact arithmetic here starts after the simulated light responses have been reduced to binary64 losses.

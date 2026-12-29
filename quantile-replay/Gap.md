# How much can a replay search miss?

An eight-bit weight uses 255 midpoint positions. A [binary search](README.md) needs just eight probes when a coordinate changes once. If it can switch back and then change again, an indistinguishable answer can be wrong by **127 positions**. That is nearly half the grid. This is a worst case for an invented binary sequence, not an error observed in the cooling replay.

## A transcript leaves gaps

Consider one coordinate with left endpoint A and right endpoint B. Include both endpoints when counting transitions. On the grid, the desired count is the number of A symbols. A candidate count c predicts A at positions 0 through c−1 and B thereafter.

The search always locates two adjacent opposite symbols at positions c−1 and c, using the endpoints at −1 and S when needed. Each comparison replaces one end of the bracket by its midpoint. At width b the grid has S = 2ᵇ−1 positions. The discarded half at each comparison contains a run of unprobed positions. Its length is one less than a power of two. Over the entire search the positive lengths are

    2^(b−1)−1, 2^(b−2)−1, …, 1.

Each run lies between observed symbols that agree. The final bracket already accounts for one transition. A change inside any run must spend at least two more transitions to get back to the same symbol. With at most three transitions in total, the only possible discrepancy is a single contiguous block in one run. Flipping a whole run attains its length as an absolute count error and preserves every probe. The longest run therefore gives the sharp bound.

## Extra probes for a specified tolerance

Suppose we can reject the search result when a further probe contradicts it. To guarantee absolute count error at most e on acceptance, each run of length g needs exactly

    floor(g / (e+1))

additional probes on the consistent transcript. Divide the run into disjoint blocks of e+1 points, ignoring a possible shorter tail. If any full block is missed, it can be flipped unseen. This argument also applies to an adaptive verifier following the same answers. Conversely, probing the last point of every full block leaves no gap longer than e. Sum the costs across runs.

| Bits | Original interior probes | Largest possible error | Extra for exact count | Extra for error ≤ 1 | Extra for error ≤ 7 |
|---|---:|---:|---:|---:|---:|
| 1 | 1 | 0 | 0 | 0 | 0 |
| 4 | 4 | 7 | 11 | 4 | 0 |
| 8 | 8 | 127 | 247 | 120 | 26 |

The cost assumes the original search has already run. It excludes the two endpoints. It does not count shared simulator work across coordinates or provide a way to reconstruct a rejected history.

## Where it breaks

At four bits, a search returning zero observes B at indices 7, 3, 1 and 0. Put A at 4 through 6 and 8 through 14, B elsewhere on the grid. The search still returns zero but the true count is ten. Including the endpoints there are five transitions, beyond the assumed limit. No finite-grid check here excludes additional changes between samples.

The [plan](GapPlan.md) distinguishes this constructed check from the original data. The [calculation](gap.py) checked every possible search result and every tolerance at widths 1, 4 and 8. The [independent enumeration](test_gap.py) tested all binary strings at widths 1 and 4. At four bits, 576 strings met the transition limit. For each possible search result the test evaluated all subsets of the remaining probes and recovered the stated cost. See the [table](gap.txt) for additional tolerances within each grid.

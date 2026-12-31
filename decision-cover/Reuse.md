# Paying once for a shared weather history

A forecast call can replay part of a trajectory the planner already evaluated. If those states are reusable, the ordering that minimizes calls need not minimize the amount of computation. In [one four-scenario example](#how-expensive-can-retrieval-be), a fixed order making **404 calls** beat every fixed order making **378 calls** when the two stages cost the same. The difference disappeared when retrieving a saved first stage cost just 1/27 of recomputing it.

## Cost convention

Use the [previous four-scenario comparison](Queries.md). A query reveals both trips' success bits at one index. Stop as soon as all completions agree on a choice. A fixed order can stop early. An adaptive order may additionally change the next index after each answer.

Here both observations concern one site at two times. Restrict to nested input partitions, so every late group has one early parent. The earlier and later observations can correspond to either A or B. Preserve A's priority. Allow either response at any unseen group. Consider one deterministic state transition with an exactly reusable history, a stable readout and no hidden dependence on the scenario index.

Charge the first stage once per distinct early group and the second stage once per distinct late group. In the table **1+3** means one unit for a new early group and three units for a new late group. Flat charges one per query regardless of reuse. This approximation omits bookkeeping, memory and batching. These are synthetic cost units.

## What changed?

For each weight order there are 15 equal and 90 strictly nested pairs of partitions, counting both assignments to A and B. For equal partitions, fixed and adaptive flat costs are 1,908, 1,660, 1,792 and 1,040 for weights 1111, 1234, 2233 and 1248 respectively. Charging by stage simply multiplies each by the sum of the two prices. No gains or losses occur.

For the **90 strictly nested pairs** in each row, sum costs over all consistent tables, counting each once per pair. Select the best order separately for each pair. Improved counts pairs with lower adaptive cost. New and Lost count gains appearing and disappearing relative to flat. Peak is the largest fractional saving against the best fixed order on any one pair. Low and High sum the best and worst charges among orders tied for the fewest calls within each pair. All and Some count pairs where all or at least one such order costs more than the fixed optimum. Some includes All.

| Weights | Price | Fixed | Adaptive | Improved | New | Lost | Peak | Low | High | All | Some |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1111 | Flat | 9830 | 9830 | 0 | 0 | 0 | 0 | 9830 | 9830 | 0 | 0 |
| 1111 | 1+1 | 17586 | 17058 | 34 | 34 | 0 | 1/18 | 17974 | 17974 | 32 | 32 |
| 1111 | 1+3 | 37554 | 36826 | 50 | 50 | 0 | 5/173 | 37634 | 37634 | 16 | 16 |
| 1111 | 3+1 | 31902 | 31274 | 34 | 34 | 0 | 3/83 | 34262 | 34262 | 50 | 50 |
| 1234 | Flat | 8664 | 8622 | 5 | 0 | 0 | 8/177 | 8664 | 8664 | 0 | 0 |
| 1234 | 1+1 | 15616 | 15296 | 34 | 30 | 1 | 1/15 | 15848 | 15872 | 23 | 24 |
| 1234 | 1+3 | 33100 | 32606 | 40 | 35 | 0 | 33/680 | 33176 | 33200 | 10 | 11 |
| 1234 | 3+1 | 29122 | 28504 | 34 | 30 | 1 | 19/259 | 30216 | 30288 | 31 | 32 |
| 2233 | Flat | 9236 | 9166 | 7 | 0 | 0 | 13/186 | 9236 | 9236 | 0 | 0 |
| 2233 | 1+1 | 16676 | 16182 | 35 | 31 | 3 | 9/152 | 16788 | 16860 | 17 | 19 |
| 2233 | 1+3 | 35216 | 34622 | 44 | 37 | 0 | 14/325 | 35260 | 35332 | 9 | 11 |
| 2233 | 3+1 | 30816 | 29970 | 35 | 31 | 3 | 3/64 | 31892 | 32108 | 37 | 39 |
| 1248 | Flat | 5366 | 5362 | 2 | 0 | 0 | 1/92 | 5366 | 5366 | 0 | 0 |
| 1248 | 1+1 | 10248 | 10248 | 0 | 0 | 2 | 0 | 10274 | 10298 | 9 | 12 |
| 1248 | 1+3 | 21006 | 21002 | 2 | 0 | 0 | 1/360 | 21006 | 21030 | 0 | 3 |
| 1248 | 3+1 | 19960 | 19960 | 0 | 0 | 2 | 0 | 20090 | 20162 | 9 | 12 |

With equal stage costs, adapting the next query helped in 103 of 360 strictly nested pairs, compared with 14 under flat charging. Of these, 95 gained a benefit and six lost one. These counts measure how the assumed costs change the ranking. They do not estimate the frequency of a benefit in actual weather.

[Two calculations](reuse.py) agree for all 24 fixed orders and the optimal adaptive cost. One splits complete tables on observed answers. The other assigns a free bit to each unknown group, keeps sets of already paid groups and applies the [possible-choice bounds](Missing.md). The calculations reproduce the earlier flat totals and preserve summaries under weight reversal.

## How expensive can retrieval be?

After the comparison, we selected the first equal-weight case in enumeration order with A strictly coarser, a strict adaptive saving at equal stage prices and no call-minimizing fixed order attaining the fixed cost minimum. A groups scenarios 1 and 2 together and has distinct groups for 3 and 4. B has four distinct groups. This gives seven free bits and 128 tables.

Let N be the number of queries and D the number of distinct early groups evaluated, summed over those tables with a new cache each time. Let an early stage cost x relative to a late stage of one. Retrieving a previously computed early state costs a fraction h of the early stage price. The total is

    N + x [D + h (N − D)].

[Direct enumeration](retrieval.py) gives four possible (N,D) pairs across all fixed permutations. With free retrieval the lower envelope is

* (378,344) up to x = 13/14, for example order 1,3,4,2.
* (404,316) from 13/14 through 3/2, for example order 1,3,2,4.
* (428,300) from 3/2 upwards.

Adjacent lines tie at their boundary. The remaining pair (410,376) is dominated. With x = 1 the two leading orders cost 722 + 34h and 720 + 88h, equal at h = 1/27. At that price the second order's two-unit saving vanishes.

| Retrieval fraction at x = 1 | Best fixed | Adaptive |
|---|---:|---:|
| 0 | 720 | 680 |
| 1/2 | 739 | 719 |
| 1 | 756 | 756 |

The adaptive values agree between complete-table recursion and conditional expectation over unrevealed bits. No timing or game outcome was measured. Reuse is valid only if the cached state gives identical subsequent observations. The calculation does not allow a planner to see future responses before choosing which scenario to query.

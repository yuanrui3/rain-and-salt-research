# When does the next forecast query depend on the answer?

Consider a predictor that can evaluate one weather scenario at a time. A call returns both trips' success bits. Stop as soon as [all possible completions](Missing.md) choose the same action. Is it worth choosing the next scenario after seeing the previous answer? For three scenarios we found no benefit over the best fixed ordering in the cases below. For four it sometimes saves calls, even with nested input groups.

## A decision tree that saves eight calls

Use four scenarios with weights 1, 2, 3 and 4. A shares one input across scenarios 1, 2 and 3. B shares one across 1 and 4. All other inputs within a trip are distinct. A has two free bits and B has three, giving 32 equally counted tables. Trip A has priority over B on ties above half. Home wins ties at half.

Query scenario 1 first. This reveals six units of success or failure for A and five for B.

* If B fails, B cannot beat home. Choose A if its first bit succeeds, otherwise stay home.
* If B succeeds and A fails, A cannot win. Query scenario 2, then 3 only if B fails on 2. Choose B if either succeeds, otherwise stay home.
* If both succeed, query 4 next. If A succeeds there, A wins even a tie. Otherwise A scores six. Check 2, then 3 only if needed. Either B success pushes B above six. Otherwise A wins.

Over the 32 tables the first call costs 32. The second branch adds 12 calls and the third adds 14. That is **58 calls against 66** for the best fixed permutation with the same early stopping, a saving of 4/33. The [executable example](four.py) checks every choice.

## How we counted

We count every feasible table equally within each pair of partitions. Scenario weights affect the decision, not this counting convention. Costs are summed calls, not milliseconds. A fixed policy chooses a permutation before seeing any outputs and stops when the decision is determined. An adaptive policy chooses the next index on each branch. Both know the weights and partitions. Neither knows future observations. Hindsight chooses the shortest certificate separately for each complete table, which can require knowing the answer in advance.

For a set of remaining tables with one common action the cost is zero. Otherwise a query costs one call per remaining table. Add the optimal costs for the subsets giving each answer and minimize over the next index. A second calculation uses only the revealed bits, counting each unseen input group as a free bit. All fixed permutations are evaluated with stopping.

## Three scenarios

[Three-member check](queries.py) also enumerates every rule for choosing the second index from the first answer. After that there is at most one index left. In each row the best fixed and adaptive cost agree for every partition pair. Heavy first queries the greatest weight first, breaking ties by index. Nested includes equality and either direction of refinement.

| Weights | Pairs | Full | Heavy first | Best fixed and adaptive | Hindsight |
|---|---|---:|---:|---:|---:|
| 1,2,3 | 19 nested | 1164 | 668 | 660 | 594 |
| 1,2,3 | 6 crossed | 288 | 140 | 138 | 116 |
| 2,2,3 | 19 nested | 1164 | 800 | 768 | 663 |
| 2,2,3 | 6 crossed | 288 | 158 | 128 | 108 |
| 1,3,5 | 19 nested | 1164 | 506 | 498 | 477 |
| 1,3,5 | 6 crossed | 288 | 124 | 122 | 108 |

## Four scenarios

After seeing the three-scenario results we extended the comparison to all 225 ordered pairs of four-member partitions per weight order. Each row pools the calls for those pairs. Improved counts strict reductions. The last column is the greatest reduction divided by the fixed cost for any one pair in that row. Reversing weights preserved the optimized summaries.

| Weights | Pairs | Improved | Fixed | Adaptive | Saved | Greatest fraction |
|---|---|---:|---:|---:|---:|---:|
| 1,1,1,1 | 105 nested | 0 | 11738 | 11738 | 0 | 0 |
| 1,1,1,1 | 120 crossed | 30 | 8700 | 8460 | 240 | 4/77 |
| 1,2,3,4 | 105 nested | 5 | 10324 | 10282 | 42 | 8/177 |
| 1,2,3,4 | 120 crossed | 8 | 7892 | 7852 | 40 | 4/33 |
| 2,2,3,3 | 105 nested | 7 | 11028 | 10958 | 70 | 13/186 |
| 2,2,3,3 | 120 crossed | 20 | 8308 | 8204 | 104 | 1/15 |
| 1,2,4,8 | 105 nested | 2 | 6406 | 6402 | 4 | 1/92 |
| 1,2,4,8 | 120 crossed | 0 | 5522 | 5522 | 0 | 0 |

**Failed control.** We initially assumed a constant B prediction and a majority-weight scenario meant one query always sufficed. The check failed. If B succeeds everywhere, A winning only on weight eight loses 8 to 15. If A wins everywhere it ties and takes priority. Both give the same answer on weight eight. The corrected control holds A constant instead. A either wins outright or leaves B to beat home using the majority bit. The comparison rules and weight sets stayed fixed.

These are synthetic diagnostics. Nested groups are relevant to successive prefixes of a common forecast. Crossed groups require different input projections. No real forecast frequencies, elapsed-time advantage or improvement in realized utility follow. A benchmark with fixed computation should keep that budget unchanged.

# Counting every transition still misses seven split readings

Two synthetic weather sequences start and end low and have identical counts for every adjacent pair. One separates the two frost readings three times, the other ten. Both agree at the last stamp. A [cut list](QuietCuts.md) preserves counts for arbitrary starting pairs. Thus the final reading alone conceals a large difference in the time spent apart.

With exact states and equally likely words, even an optimal predictor given both endpoints and all transition counts incurs mean squared error 1.3634 in the number of splits. Its optimal final classification still makes 1,910 errors in 131,072 words, tying the constant prediction of agreement. Windows of five goals reduce those errors to 1,026. On a three-bit grid, four-goal counts plus endpoints already determine final agreement, while the number of splits still varies for 77,326 words.

## What information is missing?

Every word has 17 common updates. Read the [same two starts](QuietChance.md) at stamp zero and after each update. Equal transition counts and starts imply equal word probabilities under any fixed first-order homogeneous binary Markov weather model. The frost response depends on order within that class. The risks below weight words uniformly, so they do not describe a fitted weather model.

For each window length k, group by the first and final k−1 goals and the histogram of overlapping k-goal windows. Within each group the mean minimizes squared error and the majority label minimizes classification errors. All words are included. These are limits for the specified inputs. No training or test split is involved.

Columns give k, fractional bits (0 for exact), groups, words in groups with variable count, maximum count range, mean squared error and final errors. The two binary strings under the exact k=2 row give the first maximal example, followed by split count and final split indicator.

```
1 0 18 131070 7 1.68026897 1910
1 3 18 131070 9 0.880831843 18
1 12 18 131070 7 1.67932037 1918
2 0 274 131034 7 1.36341142 1910
00000001011010110 3 0
00110100100000110 10 0
2 3 274 131032 7 0.735174219 15
2 12 274 131034 7 1.36768205 1918
3 0 3738 130520 7 1.09239836 1908
3 3 3738 127325 7 0.566215881 12
3 12 3738 130522 7 1.09751335 1916
4 0 29524 118766 6 0.643019065 1818
4 3 29524 77326 5 0.263941846 0
4 12 29524 118667 6 0.644068316 1831
5 0 87298 52520 5 0.194816014 1026
5 3 87298 21350 4 0.0662133111 0
5 12 87298 52507 5 0.195404198 1032
```

Run `python -B inheritance/test_quiet_order.py`. The [checks](QuietOrderPlan.md) reconstruct groups from strings, recompute centered states and compare conditional variances with frequency-weighted pairwise differences.

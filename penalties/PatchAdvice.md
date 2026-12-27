# How precise must a forecast be to shorten the record?

In the [threshold experiment](PatchThreshold.md), if both sides know a window of **w consecutive possible queries**, the encoder needs exactly **w+1 messages**. The decoder additionally knows the actual query. For example, seven possible rates require three bits even if there are 1,024 possible starting depths. Knowing only that any of 1,023 queries might arrive requires ten bits.

Number states from 0 through M−1. Query j asks whether the state index exceeds j. For a window starting at s, encode the index minus s clipped to [0,w]. This is the number of positive answers in the window. The decoder compares it to j−s. All w+1 counts occur, and any distinct counts disagree on a query. The [output separation](PatchThreshold.md) makes that disagreement incompatible with one-level tolerance in frost or registered roughness. Direct signature checks found no decoding errors on the planned windows.

## If some decisions can be wrong

Without a forecast, minimize wrong survival decisions over all M(M−1) equally weighted state/query pairs. With K messages, write M = qK + r, 0 ≤ r < K. The minimum number wrong is

    (K−r) floor(q²/4) + r floor((q+1)²/4).

To see why, fix the set of n states sharing any one message. A decoder can vote separately for each query. A median state gives a majority answer at every query, including a permissible choice at ties. Each index then pays its distance to the median because that many thresholds separate them. Even if assignments are unrestricted, ordered distinct indices are at least one apart. Packing them consecutively minimizes the sum at floor(n²/4). Its successive increments are nondecreasing, so balancing group sizes cannot increase the total cost. Consecutive groups of sizes q and q+1 attain the bound simultaneously.

An independent partition search checked every K through M for M = 4, 6, 8 and 10. Larger runs compared the constructive code with direct votes in balanced groups.

| Occupied messages at M=1,024 | Full-range depth field with centre decoding | Restricted-grid optimum |
|---|---:|---:|
| 8 | 39,890 | 32,768 |
| 14 | 20,252 | 18,722 |

These counts compare a task-specific code with the previously measured depth fields on a narrow interval. They match occupied messages only. The general fields also represent depths outside the interval. No forecast probabilities, expected game errors or runtime savings follow from this uniform enumeration.

[Plan](PatchAdvicePlan.md) · [Construction](patch_advice.py) · [Independent check](test_patch_advice.py) · [Results](patch-advice.txt)

Window rows give M, w, number of starts, messages, bits and wrong decisions. Uniform rows give M, K and wrong decisions.

# When the clock is known, can the order still matter?

**Yes, in a sensitivity test. The primary test found no changed decisions.** Both estimates know exactly when all four images were taken. Both have the current observation and the number of positives among the three earlier observations. Only one knows which earlier images were positive. In the [previous example](Cadence.md) we varied the clock available to the filter. Here we vary only the information about the bits.

For 1001 with gaps of 60, 40 and 40 ms and a switch probability of 1/100 per 10 ms, the ordered estimate of a positive final state is **0.49569**. Pooling all histories with one earlier positive and a positive current observation gives **0.55760**. The oldest positive is separated from the rest by the longest interval. The two more recent negatives outweigh it and the current positive in the ordered estimate.

## Complete comparison

The [plan](TimedCountPlan.md) fixes the settings. All words are weighted by their probability under the given schedule. We pool joint masses before conditioning, without treating permutations as equally probable. Each observation has an independent 1/4 error probability. The initial state is balanced. Decisions use a positive vote at or above 1/2.

| Switch per 10 ms | Gaps in ms | Schedules with any different vote | Range of mean Brier loss saved by order |
|---|---|---:|---:|
| 1/25 primary | 40, 50, 60 | 0/27 | 0.001929 to 0.004437 |
| 1/100 | 40, 50, 60 | 3/27 | 0.000500 to 0.001100 |
| 1/50 | 40, 50, 60 | 0/27 | 0.001206 to 0.002659 |
| 1/20 | 40, 50, 60 | 0/27 | 0.001953 to 0.004650 |
| 1/25 analytical stress test | 10, 50, 200, 1000 | 9/64 | 3.08 × 10⁻¹¹ to 0.021591 |

Only 0110 and 1001 changed votes in the three manufactured streams, each starting with a 60 ms gap and ending with 40 ms. For 60, 40, 40 ms the rules disagree with probability about 0.07513, yet expected error falls only from 0.18283 to 0.18218. Both votes are nearly equally costly near the threshold. The first analytical counterexample in lexicographic order has gaps 50, 10, 10 ms and disagreement probability 63417940113/781250000000. The stress grid bypasses the window constructor. No grid had a tie.

See [all 172 schedules](TimedCount.csv) for exact disagreement probabilities, the affected words, losses, errors and tie mass. The current-only Brier loss is 3/16 on every row. Subtract the two successive Brier differences to obtain first the count loss and then the ordered loss. Numeric columns other than the exact fractions use up to 12 significant digits. The grids do not estimate how often any schedule occurs.

## An exploratory boundary

Let r, t and u be the three successive retention factors. For a gap of n steps at switch probability q the factor is (1 − 2q)ⁿ. Assume all three factors lie strictly between zero and one. With the same sensor and prior, **some ordered and count votes differ exactly when**

    (1 − u)(4 − r) ≤ (4u − 1)t(1 − r).

To see why, take current observation 1. Singleton groups agree. Adding a positive observation adds a fixed positive log likelihood a, a negative subtracts a, and each transition strictly shrinks the magnitude of any nonzero log odds while preserving sign and order. For 0101 the odds on the log scale after two observations are positive, so after three they exceed −a. For 0011 the first two leave more than −2a, so the third again leaves more than −a. Both finish positive. Every word with two past positives dominates one of these words bit by bit. Only 1001 remains, together with its complement for current 0.

Write m for twice the posterior probability minus one. A transition scales m by its retention factor. A bit with sign b in {−1, 1} changes m to (m + b/2)/(1 + bm/2). For 1001, put D = (1 − r)/(1 − r/4). After two observations m = −D/2. After three it is −(1 + tD)/(2 + tD/2). Applying the last transition and positive bit makes the posterior at most 1/2 exactly under the displayed inequality. Strict inequality splits the group, so no common vote can match it. At equality, the two other orders have positive margins and the pooled vote stays positive. The complement 0110 ties and is called positive even though its pooled vote is negative. Only this last disagreement has zero excess error at equality.

Run `python3 -IB verify_timed_count.py` here. [The calculation](timed_count.py) checks nested Brier differences and classification costs. [The verifier](verify_timed_count.py) checks 2,752 integer likelihood pairs against the closed form and regenerates the CSV. An additional off-grid control sums all hidden paths at r = t = 1/2, u = 5/6 to check equality.

These are synthetic observations on manufactured clocks. The calculation gives a reason to match the clock when comparing history features. It says nothing about actual rates of windshield contamination, clearance delays, lane accuracy or vehicle safety.

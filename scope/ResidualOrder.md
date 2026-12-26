# What must survive rounding to test a future common shift?

The [compatibility examples](CompatibilityGuide.md) show that four frost codes can hide opposite answers. An archive that already stores the two starting codes can answer the question for **every future pair of target codes** by also keeping one of three labels per starting pair. Record whether the first input minus its code is smaller than, equal to or larger than the second input minus its code. A fixed-width field takes two bits.

## Decoder

Let x and y be the continuous inputs in byte units, with starting codes a and b under half-up rounding. Write e = (x − a) − (y − b) and m = (i − j) − (a − b) for target codes i and j. Each residual lies in [−1/2, 1/2), even at saturation. Thus −1 < e < 1. The [interval test](CompatibilityPlan.md) compares m − e with −1 and 1. Since m is an integer, its decision is unchanged if e is replaced by −1/2, 0 or 1/2 according to its sign. Retain the clipping exceptions from the original test.

For interior targets this gives the following rule.

| Change m | Feasibility |
|---|---|
| 0 | Always |
| +1 | First residual strictly larger |
| −1 | First residual strictly smaller |
| Absolute value at least 2 | Never |

For example, m = 1 and e = 0 gives equality at the excluded upper endpoint. Treating a tie as a positive residual difference gives a false positive.

## Why three labels can be necessary

Fix both starting codes at 10. Take y = 10 and x in {9.75, 10, 10.25}. Ask about targets (10, 11) and (11, 10). The two answers are respectively (yes, no), (no, no) and (no, yes). The encoder sees identical starting codes and must choose its label before seeing the query. Any two-label scheme must confuse two of these states. This proves a worst-case requirement for a deterministic exact summary per pair. It says nothing about average bitrate or a fixed query known at encoding time.

This saving depends on a joint encoder. With independent encoders and arbitrary real inputs, even one finite alphabet for the first history fails. Two distinct starting values inside code 10 must share a label. Set the second input between them and ask about (11, 10). The first label and second input are the same in both queries but the correct answers differ. For finite-precision inputs choose the second input equal to the smaller of the two. One comparison ties and the other is strictly positive. Thus the first encoder needs at least as many labels as there are representable values in that cell, assuming both histories admit the same values.

## Deciding feasibility versus finding an offset

Consider the same target (11, 10) for two starting pairs, (10.25, 10) and (10, 9.75). Both records store (10, 10, larger). The first requires an offset in [0.25, 0.5) and the second in [0.5, 0.75). These disjoint sets admit no single witness for that record. Even the yes or no answer could differ if the offset had to stay within ±0.4.

## Scope

This [decoder](residual_order.py) preserves one predicate about a shared shift before coverage. It cannot recover the original inputs, a suitable offset magnitude, material appearance or a physical history. The two-bit field is additional metadata per already paired observation. It does not reduce the size of a game texture. Run `python scope/test_residual_order.py` for direct checks against offset enumeration. For each of 121 invented starting pairs on a quarter-code grid the test checks all 218² target pairs. Every change occurs at a grid point and saturation covers both tails.

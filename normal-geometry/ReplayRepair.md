# One storm can restore both rankings. A second can undo it.

We used the [same weighting](ReplaySource.md) that made the 13-bit replay rank both models differently from continuous frost. For each selected pair we restored all eight continuous frost inputs while keeping binary32 network and site arrays, coverage and weights fixed. A successful subset makes both RMS gaps strictly positive again. This criterion tests the direction of two comparisons. It does not test overall accuracy.

| Restored pairs | Subsets checked | Both rankings restored |
|---:|---:|---:|
| 0 | 1 | 0 |
| 1 | 164 | 8 |
| 2 | 13,366 | 1,193 |
| 3 | 721,764 | 89,587 |

The first successful single restoration in storage order gave gaps of +0.145534 and +0.741926 millionths in RMS normal chord and roughness. Restoring another pair revoked agreement in **84 of 1,304** ordered extensions of the eight successful singletons. Every restored row matches the continuous target at that row. The aggregate ranking can still move away from it because errors elsewhere had opposite effects.

For each channel we summed weighted squared drift differences before taking any square roots. Changes to different rows then add independently. The sum of the k largest changes in each channel gives its own upper bound. Enumeration attained both marginal bounds, with no requirement that the same subset attain both. We reconstructed the first successful hybrid and verified its two RMS gaps.

A separate check converted all supplied binary64 endpoints and weights to integers using common powers of two. It recomputed the signed contrasts at all 16 sites and compared the exact signs on every subset. No ties occurred. Rendering the mixed input again reproduced the first successful hybrid exactly. The integer check concerns rounded endpoint values, without asserting exact evaluation of the network.

* [Subset plan](ReplayRepairPlan.md), [search](replay_repair.py), [counts and marginal bounds](replay-repair.txt).
* [Exact check plan](ReplayExactPlan.md), [integer audit](replay_exact.py), [results](replay-exact.txt).

## What a small refinement changes

Keep the 7,616-byte base intact. Append one byte identifying a pair and either eight full replacement codes or eight refinements of its existing 13-bit codes. A refinement divides each rounding cell, clipped at zero and one, into equal subintervals and uses the selected midpoint. This can move an exact endpoint inward. The format and precision are assumed known.

| Extra precision per value | Appended bytes | Successful singletons | Also successful with continuous inputs |
|---|---:|---:|---:|
| Full 14-bit codes | 15 | 8 | 6 |
| Full 15-bit codes | 16 | 8 | 8 |
| Full 16-bit codes | 17 | 8 | 8 |
| 1-bit refinement | 2 | 8 | 6 |
| 2-bit refinement | 3 | 7 | 7 |
| 3-bit refinement | 4 | 8 | 8 |

The two-byte patch matched the count of continuous restorations but changed which pairs succeeded. Two bits per column cut mean absolute frost error from 15.37 to 7.65 millionths while losing two successful pairs and gaining one. Three bits per column recovered the exact set of successful singletons. These choices were evaluated retrospectively. The test supplies no rule to choose the row on new weather. A [uniform weight test](ReplayGuarantee.md) separates sign protection from preserving score magnitudes.

All encoded patches decoded exactly. Direct hybrid scores agreed with the additive sign decisions for every candidate. See the [patch plan](ReplayPatchPlan.md), [implementation](replay_patch.py) and [error and overlap table](replay-patch.txt).

# Equal shares can conceal dependence

This retrospective sensitivity calculation reuses the [defrost differences](aligned.txt). Keep all eight tiles equally weighted. Keep rain first and cold first equally frequent overall. Unlike the [block origin test](AlignmentResponseResults.md), allow each tile to see a different mix. No nights are resampled. Within a tile and order all nights still carry equal weight.

For tile i let rᵢ and cᵢ be the compact minus full differences in squared normal response loss after rain first and cold first at one origin. Set sᵢ = rᵢ − cᵢ. The rain-first share pᵢ is between ½ − b and ½ + b, with 0 ≤ b ≤ ½ and Σpᵢ = 4. With M the original equal-weight mean, the loss difference is

    M + Σ (pᵢ − ½) sᵢ / 8.

Sort the eight slopes. Let H be the sum of the largest four minus the sum of the smallest four, divided by eight. The attainable interval is exactly [M − bH, M + bH]. Transferring weight from a smaller to a larger slope can only increase loss, so the maximum puts the largest share on the largest four. Reverse the assignment for the minimum. Interpolate for every interior value. Ties do not affect the bounds.

To guarantee a compact advantage for every permitted assignment at every origin requires M + bH < −10⁻¹² at each origin. Use exact fractions from the per-tile decimals. Report the first b where any guarantee fails and a single fixed assignment witnessing failure. At b = ½ also enumerate all 70 ways to give four tiles only rain first and four only cold first. Apply each assignment unchanged across all origins. Count assignments for which the compact method wins everywhere. These are corners of a sensitivity region, without probabilities. They do not represent independent observations.

The [check](test_balanced_orders.py) enumerates all corners independently of the slope calculation and compares the envelopes at b = 0, ⅛, ¼ and ½ and at every relevant boundary. This uses no new engine measurements, predictions or held-out data.

## What survives the change?

**With one common assignment of weather to tiles, the compact encoding wins at least 14 of 16 origins.** This bound is sharp even if the overall weather shares remain exactly equal. By comparison it won at all 16 when every tile had the same mix.

The first tie occurs at (0, 1) when b reaches 2677129331081173985 / 8589158453141321542, about 0.311687. Give tiles 72815, 72816, 72820 and 72821 the larger share and the others the smaller one. A 20% to 80% range still guarantees all 16 wins. Allowing 18% to 82% permits a strict loss with this assignment.

| Origin | First tie b, rounded | Largest difference at b = ½, in millionths |
| --- | ---: | ---: |
| (3, 0) | 0.449427 | +0.027327 |
| (0, 1) | 0.311687 | +0.101090 |
| (1, 3) | 0.330537 | +0.108227 |
| (2, 3) | 0.327601 | +0.111875 |
| (3, 3) | 0.410086 | +0.022100 |

The other eleven origins always favor the compact method. Of the 70 extreme assignments, 51 gave 16 wins, 18 gave 15 and one gave 14. The last gives rain first only to tiles 72816, 72818, 72820 and 72821. Its differences at (0, 1) and (1, 3) were +0.012368 and +0.069288 millionths of a squared unit.

## Why no intermediate mixture can do worse

Counting corners alone cannot bound the number of losses in the interior. For example two differences could be (+3, −1) at one end of a segment and (−1, +3) at the other. Each endpoint has one loss, the midpoint two.

Call the five table rows A through E, using each letter for its loss difference. Every triple except ABC contains one of the pairs AD, AE, CD, CE or DE. For each such pair the largest possible **average** difference is below −0.007 millionths. For ABC the largest possible (3A + 7B + 7C) / 17 is below −0.00008 millionths. These are linear objectives. Each reaches its maximum at one of the 70 corners, by the same sorting argument. Both bounds are strictly below the tie boundary of −0.000001 millionths. Thus every triple includes a strict win, even at an interior mixture. The weights 3, 7, 7 were found retrospectively by trying small integers.

This bound needs a common assignment across origins. Choosing a different assignment for each row could remove five wins. Neither calculation predicts local weather or shows a perceptible change.

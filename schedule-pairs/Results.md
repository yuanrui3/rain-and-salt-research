# The same predictions gave opposite rankings when we paired the histories differently

**The lower interaction weight gave a slightly smaller thickness response error when the two simulated histories updated together. With independent update times the higher weight gave a smaller error.** The coarse physical solver had less error than either fit under every pairing. The result describes a sensitivity in an evaluation of synthetic ice.

[Design fixed before these scores](https://github.com/yuanrui3/rain-and-salt-research/blob/7ed8edd5e8d8853aac6e9053a0780c6b27929dcc/schedule-pairs/Plan.md) · [Original input recovery](README.md) · [All nine methods, differences and witnesses](results.txt)

## Only the pairing changed

Each of 164 synthetic storms had two histories, wet-first and dry-first. We measure the ice left by the first history minus the ice left by the second. During a final block of common weather each history received a checkpoint eight minutes after the start or eight minutes before the end. We kept every prediction and reference fixed. Each history used each checkpoint half the time.

We compared early with early and late with late, then early with late and late with early. For independent scheduling we averaged the errors for all four combinations. This is an exact average over the four choices. No random schedule was sampled.

| How checkpoints were paired | Lower weight | Higher weight | Scaled control | Coarse solver |
|---|---:|---:|---:|---:|
| Matched | 0.00163026 | 0.00163155 | 0.00163189 | 0.00032035 |
| Independent | 0.00197005 | 0.00195923 | 0.00197903 | 0.00032416 |
| Opposite | 0.00230984 | 0.00228692 | 0.00232616 | 0.00032797 |

Mean absolute error of the thickness response in millimetres against the ten-second reference. Only the interaction weight changes between the first two fits, from 1 to 9. The scaled control matches the total weight while preserving the original proportions.

![The difference in thickness error goes from positive with matched timing to negative with independent and opposite timing. The four cell frequencies change while each row and column retains weight one half.](pairing.svg)

**Both fits got worse under independent timing.** The lower weight lost more ground, so the higher weight overtook it. Their difference, higher minus lower, went from +0.000001284 mm to −0.000010818 mm. Using the two-second reference retained the reversal. The small differences have no established perceptual significance.

An error common to both histories can cancel when their timestamps match. For example, suppose each history ends 1 mm too thick with an early checkpoint and 1 mm too thin with a late one. Subtracting two early predictions or two late predictions gives the right response. Subtracting an early and a late prediction gives a 2 mm error. Changing the pairing preserves the average signed prediction and every branch's endpoint error distribution. It changes the distance of the signed response from its reference.

## Could a few storms account for a reversal?

We started with matched timing and allowed selected storms to use opposite timing instead. Each switch still balances both checkpoints in both histories. The entries below give the minimum number of switches needed to reverse the comparison with the higher weight. Parentheses identify one attaining set of zero-based storm indices after eligibility filtering.

| Measure | Against lower weight | Against scaled control | Against coarse solver |
|---|---:|---:|---:|
| Thickness, ten-second reference | 1 (153) | 1 (52) | Unreachable |
| Thickness, two-second reference | 1 (153) | 1 (52) | Unreachable |
| Roughness | 2 (138, 88) | 1 (138) | Unreachable |
| Shading normal | 1 (95) | 1 (95) | Unreachable |

In all twelve comparisons the first loss of a strict preference coincided with a strict reversal or neither was reachable. For the primary comparison, switching storm 153 alone changed the signed gap to −0.000003562 mm. We chose these sets using the errors. They bound sensitivity and do not estimate the frequency of such changes in a game.

Under independent scheduling the higher weight retained its roughness advantage over the lower weight but lost its advantage over the scaled control. Both weighting controls retained smaller normal response errors under all three uniform rules. A targeted single switch could still reverse either normal comparison. The coarse solver retained its lead over the higher weight for every subset of switches on every measure. The [earlier failure](../penalties/README.md) of the joint decision rule stands.

## Reproduce and check

Run these from the repository root after the [input checks](README.md#reproduce-the-input-checks).

```sh
python -B schedule-pairs/test_score.py
python -B schedule-pairs/score.py
python -B schedule-pairs/check_results.py
python -B schedule-pairs/figure.py
```

The [scorer](score.py) checks all 108 original matched summary values. The [site audit](pair_audit.py) reconstructs the four paired errors from branch residuals and verifies both signed and squared identities. The aligned 60-second and continuous controls agree across rules to 10⁻¹². The [switch calculation](budget.py) checks sorted changes against a recursion over every switch count. Method subtraction uses exact fractions of the stored double-precision storm means. Comparisons use the declared 10⁻¹⁰ tie band before rounding.

A [separate replay](check_results.py) calls the original fits without the input recorder. It recomputes the 108 new means, 36 rankings and 24 loss or reversal checks. It tests every smaller subset for the one- and two-switch examples and uses the best attainable contribution per storm to check unreachable events. The two physical reference rates use the same starting states. The two material quantities use the original analytic target at 16 sites and the same branch-specific coverage. All observations come from the original training pairs with four-fold cross-fitting. No independent storm sample, camera data or player study entered this calculation.

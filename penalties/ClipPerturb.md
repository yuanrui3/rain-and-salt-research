# How much signal error can the high-gain comparison tolerate?

The [weather comparison](ClipBreak.md) uses computed endpoint signals. If every prediction and target can change by up to **one millionth of a linear signal unit** before clipping, the higher penalty still has larger mean squared contrast error throughout gains 60 to 64. The guarantee holds even when those changes move a reading across the clipping threshold.

At ten millionths this argument gives no guarantee. A negative lower bound alone cannot show that any permitted perturbation reverses the ranking.

## A sufficient bound

Let e be one predicted wet-minus-dry contrast minus its target, with all four endpoints capped at the same ceiling. Changing a scalar by at most δ changes its capped value by at most δ. Thus the error changes by at most 4δ and its square changes by at most

    8δ |e| + 16δ².

Apply this bound separately to both penalties and subtract the sum of their allowances from the original higher-minus-lower squared error difference. This permits more freedom than a shared target needs. We use the bound on every cell, including repetitions and cells whose two unperturbed predictions agree.

On each of 628 intervals in reciprocal gain, the original e is affine. Its maximum absolute value is attained at an endpoint. We sum the two methods’ allowances using individual endpoint maxima and subtract them from the exact interval minimum of the original quadratic difference. Each reported margin divides by the same 41,984 cells.

| Perturbation limit | Interval lower bound | Global lower bound |
|---|---:|---:|
| 0 | 4.34104 × 10⁻⁹ | 4.34104 × 10⁻⁹ |
| 10⁻⁶ | 3.25014 × 10⁻⁹ | 3.24465 × 10⁻⁹ |
| 10⁻⁵ | −9.48816 × 10⁻⁹ | −9.50289 × 10⁻⁹ |

The global check takes the smallest baseline difference and each method’s largest summed allowance over the full range. Keeping the intervals separate tightened the margin but did not change any of the eight decisions. At 10⁻⁶ the limiting interval ran from gain 60.25595 to 60.27042. Both calculations also certified 10⁻⁷ through 10⁻¹².

[Plan](ClipPerturbPlan.md) · [Calculation](clip_perturb.py) · [Checks](test_clip_perturb.py) · [Results](clip-perturb.txt). Run `python -B penalties/clip_perturb.py` and `python -B penalties/test_clip_perturb.py`. Output columns give the negative decimal exponent, interval and global margins, limiting gain interval and the two positive-margin flags. The tests include threshold crossings, a common target and repeated observations.

The perturbation radius is a hypothetical input tolerance. We have no measurement showing that a renderer or sensor meets it. This calculation holds the exposure, surface identities and evaluation histories fixed.

A [fixed-gain calculation](ClipShared.md) finds the worst attainable difference when both schedules use the same target.

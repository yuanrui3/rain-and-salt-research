# Summing the residuals did not fix the decision

Using a sum of absolute differences, all 384 nominal decisions were correct at the three specified weights. Yet even with the overhead light omitted, **228 decisions could select the wrong weather order** under the allowed 1% perturbations. Every positive weight tested analytically across the full interval also allowed strict errors.

| Overhead weight | Strictly correct | Tie at worst | Wrong possible |
|---:|---:|---:|---:|
| 0 | 146 | 10 | 228 |
| 1/3 | 134 | 6 | 244 |
| 1 | 124 | 1 | 259 |

The counts combine four material combinations on the same 16 training surfaces. [All intervals and separate groups](ring-sum.txt) use the [same panels](RingWeight.md) and change only the distance rule. The maximum-residual rule at weight zero allowed seven ties per group but no strict errors. A sum can accumulate many small coordinated changes. These counts permit those changes, without assigning probabilities to them.

## A direct way to find the most damaging observation

Take one candidate for the wrong history with code y in a particular coordinate. Let z be any correct-history template at that coordinate. A reading x contributes

    |x − y| − |x − z|

to the difference of distances before weighting. Moving x toward y by a step reduces the first term by that step. The second term can shrink by at most the same amount. Thus clamping y into the allowed code interval minimizes the difference **for every z at once**.

Apply this independently at every coordinate. The same projected reading minimizes each difference even with nonnegative weights. For a fixed wrong template the margin is the maximum of these differences over correct templates, because the decoder selects the nearest correct template. The projection minimizes that maximum too. Try all three wrong templates and take the smallest resulting margin.

After projection, each difference is a constant plus the vertical weight times another constant. The margin category can change only at a zero of one of these linear functions. The [calculation](ring_sum.py) tests the zeros and the intervals between them with exact ratios. It checks the result against intersections of linear inequalities, exhaustive small cases and independent coordinate enumeration. The [plan](RingSumPlan.md) follows the maximum-residual results. No light or template was fitted.

# Which conclusions survive randomly choosing one light?

On 512 synthetic training nights, a single random direction per light group preserved every forecast ranking when shared across the study or within each fold. The same shortcut frequently changed which shading method won. Using four independent choices instead of one per group **increased** the chance of at least one material reversal, even as it reduced the standard deviation of every estimated gap.

[Design fixed before scoring](Plan.md) · [All 72 rows and six family summaries](results.txt) · [Earlier worst cases](../display/Scope.md)

## Probability that any of 12 rankings in a family fails

Each entry concerns one or more failures among the 12 comparisons in that column. A failure includes a tie within 10⁻¹⁰ of zero. Every failure observed by enumeration was a strict reversal. The last row gives numerical upper bounds only.

| How long a choice is shared | Forecasts with versus without the arrival frost reading | Table versus neural material |
|---|---:|---:|
| Whole study | 0 / 32 | 14 / 32 (43.75%) |
| Each of four forecast folds | 0 / 1,048,576 | 759,852 / 1,048,576 (72.47%) |
| Each night | Less than 10⁻⁹⁹ | Bound of 1, unresolved |

A [subsequent lower bound](../moments/README.md) puts the chance of at least one strict nightly material reversal above 15%. The upper bound alone left this question open.

The calculation draws one of eight in-plane lights and one of four off-plane lights independently and uniformly for each block. All comparisons share each choice within the group. This gives 32 possible pairs per block and 32⁴ schedules across folds. Every individual forecast comparison favored the four-bit arrival reading in the full average. The table retained its lead with replay states for every possible assignment, even nightly. Only the eight material comparisons using forecast states contributed to the observed reversals.

For example, with ten-second replay, the combined forecast and off-plane lights, the full table error exceeded the neural error by just 0.00000226. Sharing one direction gave an assignment standard deviation of 0.00003837 and reversed the ranking for one of four lights. Drawing a direction per fold reduced this deviation to 0.00002305, yet reversed the ranking in 110 of 256 assignments. A smaller spread need not reduce the probability of crossing zero. Neither difference measures what a viewer notices.

The [earlier calculation](../display/Scope.md) deliberately selected directions using the errors. Its possible forecast reversals are consistent with a tiny probability when directions are chosen independently. All probabilities here condition on the same training responses. They cover no new storms, measured light frequencies, camera paths or rendering speed.

## Reproduce from the repository root

Run these commands in the [public environment](../README.md).

```sh
python -B sampling/test_law.py
python -B sampling/evaluate.py
python -B sampling/verify.py
```

[The evaluator](evaluate.py) checks the original full gaps and extremal schedules and uses [finite assignment calculations](law.py). Scores subtract the forecast without the reading from the forecast with it, or the neural error from the table error. A negative gap favors the first method. Each score averages absolute errors in the interaction of weather order with the defrost action. The rows include assignment standard deviations, log₁₀ probability bounds, the selected exponent parameter and exact counts where available. A bound of `-inf` means no assignment can fail. Dashes mean inapplicable or unenumerated. A family row sums the bounds, caps at one and tests against 0.05. Exact family counts account for shared choices.

[The audit](verify.py) reconstructs the interaction from angles, regroups nights by reshaping, computes variances by pairwise differences and takes unions of explicit sets of failing assignments. It checks the selected exponential bounds with scalar summation. [Fixtures](test_law.py) cover ties, zero variance, underflow and overlapping failures. The exponential bounds use floating-point arithmetic without interval certification.

A [full-grid audit](GridAudit.md) checked every candidate parameter on the independent replay. All 36 finite bounds agreed with the grid minima within the stated tolerances.

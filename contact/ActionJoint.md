# Even pairwise independence does not fix the better fallback

Suppose all three error histograms are exactly uniform and every pair of errors is independent. Is that enough to choose between the two [fallback rules](ActionFallback.md)? **No.** In this synthetic test, two noise laws with the very same pairwise distributions can favor opposite rules.

The score is the classification error of nearest center minus that of nearest box, in extra mistakes per million decisions. We keep one law across both phases and all site pairs. Each candidate is equally likely. We count a tie as half an error.

| Allowed error laws | Minimum | Maximum |
|---|---:|---:|
| Independent readings | +8.09 | +8.09 |
| All three pairs independent | −48.15 | +83.76 |
| Only individual histograms fixed | −164.47 | +517.30 |

The broadest bounds match the [permutation extremes](ActionDependence.md). This equality holds for the measured cost table. The more restrictive pairwise result needs laws beyond that permutation family, since a permutation determines the other errors from the first.

## How to check the result

Each triple has a fixed signed cost from replaying both decisions. The mean is linear in the 125 probabilities. Set their sum to one, require each marginal bin to have mass 1/5, and for pairwise independence also require every pair of bins to have mass 1/25. We can omit the fifth bin from each set of constraints because the remaining equations determine it.

For the minimum, the certificate gives a probability distribution and a weighted sum of marginal indicators below the cost at every triple. Every feasible distribution has the same expectation of that weighted sum. The supplied distribution attains it. For the maximum, apply the same test to negated costs. We search for a basis numerically and reconstruct the weights as fractions. The checker separately replays both rules on all 125 triples and verifies both the archived and newly computed certificates with exact arithmetic.

The [certificates](action-joint.txt) encode errors −2 through 2 as indices 0 through 4. An opt row gives marginal order, sign of the objective minimized and the resulting signed probability difference. Mass rows list nonzero probabilities. The dual row starts with the constant, then four indicators per coordinate and, where needed, sixteen joint indicators for each coordinate pair in lexicographic order. Multiply a probability difference by 301,568 to recover the expected difference in doubled mistake counts.

Pairwise calibration leaves uncertainty about higher-order errors. The bounds quantify its possible impact on one synthetic classification task. They do not describe a measured camera, a distribution of real player actions or a change in image quality.

[Plan](ActionJointPlan.md) · [Basis search](action_joint.py) · [Independent certificate checks](test_action_joint.py)

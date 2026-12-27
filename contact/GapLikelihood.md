# Preserving the decision can discard most of the probability

The [four-bit summary](GapMask.md) preserves whether a common transcript exists. In two previously inspected cases using the same synthetic analytic material, restricting the paths to exact readings whenever codes agree retained only **22.2% and 40%** of the original contribution to classification error under a bounded drift law.

We used the [three earlier cases](AnchorBias.md), 17 ascending calibration readings and the final target. Each world starts with a uniform error on −1, 0 and 1. Each next error is uniform among those three values within one step of the previous error. Assume equal prior probabilities. For a shared transcript the optimal error contribution equals half the smaller of its two probabilities.

| Material and phase | Common transcripts | Classification error | Restricted transcripts | Error contribution retained |
|---|---:|---:|---:|---:|
| Neural 251 | 0 | 0 | 0 | Undefined |
| Analytic 142 | 96 | 1115 / 53747712 | 32 | 248 / 1115 |
| Analytic 251 | 256 | 775 / 20155392 | 128 | 2 / 5 |

Restricting paths here means adding their original contributions without renormalizing. At phase 142 one third of the transcripts remain, but they carry less than one quarter of the total error. With independent uniform errors all shared transcripts in a case have equal probability. The retained fractions then equal the retained count fractions, respectively 1/27, 1/9 and 1/3.

## Computation

A transition from zero has three possible successors. A transition from either extreme has two. For a length-n transcript with k transitions from zero its probability is `1 / (3 × 3^k × 2^(n−1−k))`. Grouping paths by the two current errors and the two counts of transitions from zero therefore preserves both likelihoods. Within each group the larger count gives the smaller probability.

Direct enumeration agreed with the grouped calculation. We checked every ordered pair of length-three interior signals on codes 1 through 3 under both laws, including unit mass for every world and unchanged feasibility under exact resets. An [exact segment join](GapOdds.md) needs only the difference of the two zero counts alongside endpoint and mass information. The error laws are assumptions. These small probabilities do not measure camera performance. See the [plan](GapLikelihoodPlan.md), [checks](gap_likelihood.py) and [exact results](gap-likelihood.txt).

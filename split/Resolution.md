# Eight matched examples can still leave the study inconclusive

One side of the [illustrative blocked design](Results.md) has eight matched examples, or 64 variant records. They use two storms, two surfaces and two paths. What can that budget tell us?

This is a separate planning illustration after the split check. We have no performance observations. We do not add a test to any previous study or propose a sample size for a live experiment.

## Choose the independent unit first

Suppose two methods are compared on their error in the same signed weather response. Form each response at registered sites before taking distances. Average each method’s error over a fixed set of sites and views, then take one paired difference per independent group.

* **Generalization across storms with fixed surfaces and paths.** If storms are independently sampled and the comparisons are independent conditional on that fixed panel and the fitted systems, averaging the four surface and path combinations within each storm yields two signs.
* **Transfer across all three source types.** The eight examples in the crossing form one connected group under the rule that no identity can be shared between independent groups. Treating that whole crossing as one replicate yields one sign. New independent blocks would be needed to estimate variation across blocks.
* **Eight disjoint source triplets.** Eight signs could be available at the same record count if each triplet had independent sources and no additional dependencies. This takes eight identities of each type, instead of two, and gives up the within-storm crossing.

Thus the first two designs answer different questions, while the last uses more source diversity. No grouping algorithm establishes independence by itself. Repeated captures from one weather episode or a common data collection session may impose further restrictions.

## How fine is the evidence?

For illustration use one prespecified endpoint, independent fair signs under the null, no missing outcomes and a two-sided [paired sign test](https://www.itl.nist.gov/div898/software/dataplot/refman1/auxillar/signtest.htm). Define the tie rule before evaluation. The counts below refer to resolved independent groups after ties, conditional on their number. If the treatment of unresolved observations could depend on the winner, this null model requires further justification. No resolved groups gives no test.

With n resolved signs, the minimum two-sided probability under the null is 2/2ⁿ. It requires unanimity. With k favourable signs, sum the fair binomial probabilities for outcomes at least as far from n/2 as k. For a single 5% test, six resolved groups are needed even to make rejection possible. With one contrary sign, the first opportunity is nine.

| Resolved groups | Smallest two-sided p | Two-sided p with one contrary sign | Rejection probability at 80% favourable |
|---:|---:|---:|---:|
| 1 | 1 | 1 | 0.000000 |
| 2 | 1/2 | 1 | 0.000000 |
| 6 | 1/32 | 7/32 | 0.262208 |
| 8 | 1/128 | 9/128 | 0.167775 |
| 9 | 1/256 | 5/128 | 0.436227 |

The last column assumes independent signs, each favourable with probability 0.8. It counts rejection in either direction. The decrease from six to eight arises because both sizes still require unanimity. Nine permits one contrary sign. This discreteness makes the smallest attainable p a poor guide to power.

These calculations concern a directional tendency across groups. They cannot establish a mean error reduction, absence of harm, visual preference or the probability that a joint decision rule passes. A study with more than one endpoint also needs its own multiplicity and uncertainty plan.

Run `python -B split/resolution.py` for [the calculation](resolution.py) and [all counts from 1 to 16](resolution.txt). Exact enumeration of all sign strings independently checks both tails, power and null rejection probability.

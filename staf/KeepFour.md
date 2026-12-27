# If we can keep only four observations

For the second target under uneven noise, dropping lamp 4 gives the most precise prediction. Dropping lamp 3 instead gives the most precise lateral estimate of the normal, but multiplies prediction uncertainty by 3.84. A third choice, dropping lamp 6, keeps prediction uncertainty within 0.22% of its minimum and lateral uncertainty within 14.65% of its minimum.

We asked this question after examining the [known missing observation results](LostLight.md). The [comparison rules](KeepFourPlan.md) were fixed before computing these costs. The inputs are the same invented light directions and two noise models. No measured brightness enters the choice.

## Decision rule

Reserve the target and choose four of the remaining five lamps. For each target and noise model, divide each variance by its own smallest attainable value among the five designs. The balanced rule minimizes the larger ratio. Taking square roots preserves the ranking. This puts equal weight on proportional losses across two quantities. It sets no absolute accuracy threshold.

| Noise | Targets with disjoint optima | Worst Y when optimizing P | Worst P when optimizing Y | Worst of either when balancing |
|---|---:|---:|---:|---:|
| Equal | 2 of 6 | 1.50308× | 1.42696× | 1.03774× |
| Uneven | 3 of 6 | 1.26958× | 3.83740× | 1.14649× |

Entries are **standard error ratios** to the best four-observation design for the indicated quantity. Y measures the lateral component of a scaled normal. P measures the mean signal under the reserved light. Absolute uncertainty may still be high even at a ratio of one.

We include all tied choices. With equal noise the worst P for a Y-optimal choice comes from reserving lamp 6 and dropping lamp 1. Dropping 3 instead achieves both minima for that same target. The worst-case figure therefore describes what the rule permits if its ties go unresolved.

## Agreement across the entire ordering

For each target, five ways to omit a lamp give ten unordered comparisons. Under equal noise, 36 of the 60 comparisons agreed, 18 reversed and 6 tied on Y alone. Under uneven noise the counts were 34, 20 and 6 respectively. No pair tied on P in either model. Many of these comparisons share observations and none are independent test sets.

Run `python -B staf/test_keep_four.py`. The [test](test_keep_four.py) ranks rational variances and independently checks the choices by QR decomposition. The [output](keep_four.txt) gives counts in the order agreement, reversal, Y-only tie, P-only tie and joint tie. Each rule line gives the omitted ID, then Y and P standard error ratios. Worst-case pairs list target first.

The calculation assumes a known noise pattern and one target at a time. A shared set of retained lamps for many targets is a different optimization. No images or learned shading models were tested.

A [family of five-light designs](Axial.md) shows why the lateral cost has no universal upper bound.

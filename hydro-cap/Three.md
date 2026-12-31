# Three rainfall histograms recover every single-window histogram

In the [seven-hour example](Continuous.md), three carefully chosen intervals give all the information available from checking **each interval separately**, even if infinitely many intervals are allowed. Two cannot suffice for arbitrary distributions on the sixteen possible trajectories. The three still leave one probability contrast unknown. It changes the preferred outing.

The [question](ThreePlan.md) concerns exact rainfall-depth histograms with their probability weights and no way to link members across histograms. It assumes the four triangular pulses have known shapes, times and amplitudes. Measurements are fixed in advance.

## Three sufficient intervals

Write a,b,c,d for the presence of pulses centered at hours 1,3,4,6. Each full pulse supplies 9 mm. Integrating the linear ramps gives the following amounts.

| Hours | Depth in mm | Recovered label | Minimum gap in mm |
|---|---|---|---:|
| 1 to 3.5 | (36a + 63b + 9c)/8 | (a,b,c) | 9/8 |
| 3.5 to 6 | (9b + 63c + 36d)/8 | (b,c,d) | 9/8 |
| 1 to 5.75 | (144a + 288(b+c) + 81d)/32 | (a,b+c,d) | 63/32 |

Each distinct label has a different depth. An unknown error strictly less than 9/16 mm per reported member amount therefore permits nearest-depth decoding in all three histograms, if the weights are accurate. Equality can create a tie within a histogram. This is a sufficient tolerance for these windows. We have not optimized it.

Every interval missing positive area from the last pulse depends only on the first label. An interval missing the first pulse depends only on the second. An interval seeing positive area from both outside pulses contains both middle pulses in full. Its depth depends only on the third label. Thus any requested histogram can be obtained by grouping the bins of one of the three.

## Why two cannot do the same

Consider a signed change in the sixteen probabilities. If the first and second label histograms stay fixed, summing over either outside bit gives zero for every setting of the remaining three. The change must have the form

    Δ(a,b,c,d) = (−1)^(a+d) f(b,c).

The third label forces f(0,0) = f(1,1) = 0 and f(0,1) = −f(1,0). One free direction remains. The rank including normalization is 15.

With only two intervals, each histogram is a grouping of one label histogram. Even knowing two full labels separately leaves more freedom. Knowing the first two leaves all four values of f. Knowing the first and third permits changes of the form (−1)^d (b−c) g(a), with two independent choices for g. The second and third have the same ambiguity after reversing time. Repeating one label cannot help. Such signed changes yield genuine distinct laws by small perturbations of the uniform distribution. At least one of the three histograms can therefore distinguish a pair of laws the two proposed intervals cannot.

## What still goes wrong

The [two weighted laws](Window.md) differ along the remaining direction. Exact checks give the same three histograms, yet the [soil and runoff criterion](Continuous.md) favors staying home at 3/7 success in one case and traveling at 4/7 in the other. If one retains the first and second labels **as a pair on each member**, the four bits are known completely. Storing separate histograms discards this pairing.

[Exact checks](check_three.py) integrate the ramps, verify label recovery and gaps, and compare the one- and two-label ranks to the rank for all three. This finite example does not estimate how many measurements a general weather process needs.

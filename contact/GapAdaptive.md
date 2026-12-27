# The first code did not improve the shared schedule

The [fixed schedule](GapClock.md) chose stamp 12. Would an adaptive scheduler do better after seeing stamp 0? For each possible first code, sum the prior-weighted errors over all later outcomes at each candidate stamp. Take the minimum after averaging these joint masses over the three pairs. This respects the information available when the scheduler must commit. Keep the identities of the two candidates available to the final classifier in every arm.

For both priors, the first minimum was stamp 12 at every possible initial code (22, 23 and 24). The gain was exactly zero. When told the candidate pair, the scheduler could improve over a pair-specific fixed choice only for reference 142. With equal priors it picked stamps 4, 12 and 4 respectively, saving 0.073 percentage points on that pair. With prior 1/3 it picked 12, 12 and 4, saving 0.049 points. For reference 251 a varying policy tied the fixed optimum. Varying choices alone do not demonstrate information gain.

Averaged over pairs with equal priors, disclosing the candidate pair to the scheduler saved 1.31 percentage points before adapting. Then adapting saved only 0.024 points. In reverse order the first code saved nothing and pair identity supplied the entire gain. These increments depend on the order of disclosure.

We rebuilt both worlds' observation laws under the selected policies and checked the endpoint marginals. Feeding the scheduler an independent code from the predictive mixture never improved on the best fixed stamp. These results concern three selected synthetic conflicts with a known noise model. They give no general bound on adaptive sensing.

[Plan](GapAdaptivePlan.md) · [Calculation](gap_adaptive.py) · [Exact scores](gap-adaptive.txt)

The [action risk comparison](ActionRisk.md) changes the loss while holding the full observation schedule fixed.

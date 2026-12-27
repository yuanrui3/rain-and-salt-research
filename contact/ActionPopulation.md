# The comparison changes when the easy cases return

In the [matched test](ActionPositive.md) only 471 assignments could exhibit a strict reversal at an individual assignment. Should we also restrict mean error to those assignments? The answer changes the ranking in both phases. On the selected assignments the neural material had higher identification error. On all assignments it had lower error.

| Phase | Selected neural | Selected analytic | All neural | All analytic |
|---|---:|---:|---:|---:|
| 142 | 5.52269% | 5.32101% | 0.05782% | 0.05866% |
| 251 | 4.74850% | 4.41717% | 0.06431% | 0.06792% |

Each phase has 37,696 equally weighted assignments. Both materials classify perfectly on more than 98% of them. These cases shrink the mean gap but cannot change its sign. The sign change comes from cases where only one material identifies the state perfectly.

At phase 142, the 238 positive, unequal cases contributed +12.73 millionths to mean neural minus analytic error. The 120 cases only the neural material identified perfectly contributed −83.40 millionths. The 79 cases only the analytic material identified perfectly contributed +62.29 millionths. The other cases contributed zero, leaving −8.38 millionths overall.

## Does the same change affect prediction of an action?

Each cell lists the actions for which the neural material went from higher mean squared prediction error on the selected subset to lower mean error on the full set. No action changed in the reverse direction and no mean differences tied.

| Phase | Level | Roughness | Normal change |
|---|---|---|---|
| 142 | Add, halve, clear | Clear | Clear |
| 251 | Add, halve, subtract, clear | Clear | Halve, subtract, clear |

Even where identification probabilities tie, the possible changes in material can be different distances apart. Those ties can therefore contribute to squared prediction error differences. In contrast, changing material leaves the level effects unchanged at fixed sites and levels.

This is a change of population in a synthetic comparison. Neither weighting reflects measured game traffic. The mean prediction losses use each material's own response as the target. They do not measure error against a real surface.

[Plan](ActionPopulationPlan.md) · [Calculation](action_population.py) · [Independent scalar reconstruction](test_action_population.py) · [Complete means](action-population.txt)

Each means row gives the phase, score, signs of the selected and full differences, selected neural and analytic means, then full neural and analytic means. The last five terms are contributions to the full difference from both perfect, only neural perfect, only analytic perfect, equal positive and unequal positive identification errors, respectively.

The [common target comparison](ActionTarget.md) fixes both the observation model and the response to be predicted.

# Identifying a state and predicting what an action will change

In three [selected conflicts](AnchorAction.md), a single target code could come from either of two site and level combinations. Each pair was known to the predictor. We exposed 17 calibration codes in ascending order, then the target. We asked how accurately the predictor could estimate the change caused by an action at the true site.

## Why the rankings can reverse

For one transcript let u and v be the two worlds' probabilities of producing it, each multiplied by its prior. Let a and b be their respective action effects. Choosing the more probable world contributes min(u,v) to classification error and min(u,v)‖a−b‖² to squared prediction error. Under squared loss an unrestricted predictor can instead use the mean (ua+vb)/(u+v). Completing the square gives its contribution

    uv/(u+v) × ‖a−b‖².

Only transcripts possible in both worlds matter. The new coefficient lies between half and all of the smaller mass. With independent uniform errors and equal priors the two masses agree on every common transcript. Averaging then halves every positive squared loss. For a normal we predict the change vector, without projecting it onto the unit sphere.

Take phase 251 and add eight levels with a cap at 16. Under that equal-prior independent law the neural case has 9/16 of the analytic case’s classification error. But the two possible roughness effects are 0.01531 apart for the neural case and 0.01105 apart for the analytic case. Squaring that larger separation more than offsets the smaller probability. The minimum expected squared errors are 6.535 × 10⁻¹¹ and 6.056 × 10⁻¹¹, respectively. These cases use different candidate sites. They illustrate a change of metric and cannot rank the two materials on matched inputs.

## All comparisons

We used priors 1/2 and 1/3 for the first world, independent and [step-limited](GapLikelihood.md) uniform noise, four actions and three pairwise comparisons of conflicts. A reversal means the case with lower classification error has higher minimum squared prediction error. No classification errors tied within a comparison.

| Effect | Reversals | Squared error ties | Same ordering |
|---|---:|---:|---:|
| Level | 4 | 28 | 16 |
| Roughness | 8 | 0 | 40 |
| Normal change | 4 | 0 | 44 |

These 48 comparisons per row reuse three cases. They are neither independent samples nor frequencies of visible artifacts. In the step-limited model the neural case separates perfectly, so both losses vanish for every action. The observation model is hypothetical.

We checked the probability factors by grouping paths and by enumerating common transcripts. We also predicted the two effect vectors directly and summed weighted squared residuals. The [plan](ActionRiskPlan.md), [calculation](action_risk.py) and [losses](action-risk.txt) use noise codes 2 for independent and 1 for step-limited. Loss columns give the more probable world's prediction first and the posterior mean second.

A [matched control](ActionMatched.md) uses identical candidate sites for both materials.

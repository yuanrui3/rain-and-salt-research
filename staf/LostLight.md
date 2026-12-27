# One missing observation can change which error looks small

Suppose we reserve light 2 to test a prediction. In the [six-light example](Sensitivity.md) with uneven noise, the standard error of the prediction is 0.82483 times the base noise. If the observation under light 1 is unusable, this rises to 10.77364. If light 4 is unusable instead, it barely changes, to 0.82490. Yet losing light 4 increases the lateral uncertainty of the fitted normal by **27.1%**, compared with **14.8%** for light 1.

Thus even with the same target, ranking two missing observations by their effect on prediction would reverse their order for this component of the normal. This example illustrates the results after enumeration. It was selected for clarity.

## All ordered pairs

Each fit reserves one target and removes one other known observation. All 60 four-row designs retained rank three. The standard errors below are divided by the base noise level. Inflation divides each standard error by its own five-row value with the same target and noise model. IDs in parentheses are (target, erased).

| Noise | Lateral Y range | Largest Y inflation | Prediction P range | Largest P inflation |
|---|---:|---:|---:|---:|
| Equal | 1.07862–2.47364 | 2.12186× (3, 4) | 0.65004–2.74088 | 2.24581× (3, 4) |
| Uneven | 10.27926–20.87598 | 1.59997× (5, 4) | 0.82490–14.36218 | 13.06160× (2, 1) |

**Zero** pairs in either model left prediction variance exactly unchanged while increasing lateral variance. In particular, a small positive increase can disappear in rounded output. The reverse case did occur. With light 6 held out, losing any one of lights 1–3 leaves Y unchanged in both models. Only lights 4 and 5 then have a lateral component. Their opposite lateral components cancel the coupling to the other axes in the Gram matrix.

## Check

Let C be the inverse Gram matrix for the five weighted rows, and let a be the erased weighted row written as a column. Removing it adds (Ca)(Ca)ᵀ / (1 − aᵀCa) to C. The resulting change in variance along a query q is proportional to (qᵀCa)². A light direction and a lateral coordinate can therefore respond very differently.

The [exact calculation](lost_light.py) checks all nine entries of that change with rational arithmetic. The [independent test](test_lost_light.py) uses the rectangular singular value decomposition, reconstructs the earlier table and checks variances. The [complete report](lost_light.txt) includes minimum singular values, both inflation factors, and all ties for the extrema. Run `python -B staf/test_lost_light.py`.

This [planned diagnostic](LostLightPlan.md) uses invented diffuse observations, fixed visibility and known noise weights. It measures the effect of discarding a known unusable observation. A false registration left in the fit could introduce bias. No real material, roughness or learned normal was evaluated.

[Choosing four observations](KeepFour.md) compares three decision rules on these same designs.

# A good prediction can hide an uncertain normal

In the second fold of the [invented six-light example](Geometry.md), under uneven noise, the predicted intensity has a standard error of 0.825 times the base noise level. The lateral component of the scaled normal has a standard error of 10.266 times that level. The missing light has zero lateral component, so predictions under that light cannot directly test this error.

## What changed

Use the bright case with unit normal parallel to (1,0,1), unit diffuse albedo and known gains. Every light is front-lit. Fit a free scaled normal g by weighted least squares to five observations of the form l·g + error, with l a unit light direction. Errors are independent and centered. Their standard deviations are σ times a multiplier. The equal case sets all multipliers to one. The uneven case sets the multiplier to ten for lights 4, 5 and 6, the only ones with nonzero y component. This is a constructed stress test. The mask and weights use no observed responses.

Divide each retained row by its multiplier to form A. Report its smallest singular value s, the standard deviation Y of the estimated y component divided by σ, and the standard deviation P of the prediction under the omitted light divided by σ. P excludes measurement noise at the omitted light. At unit albedo and zero true y component, Y also gives the first-order lateral sensitivity of the normalized normal. All twelve designs have rank three.

| Omitted | Equal s | Equal Y | Equal P | Uneven s | Uneven Y | Uneven P |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 0.64307 | 1.10005 | 0.99961 | 0.09734 | 10.27241 | 1.40536 |
| 2 | 0.77778 | 1.07836 | 0.64941 | 0.09741 | 10.26572 | 0.82483 |
| 3 | 0.72009 | 1.06393 | 0.85796 | 0.09744 | 10.26273 | 3.31130 |
| 4 | 0.50381 | 1.60824 | 1.46148 | 0.07663 | 13.04906 | 7.91365 |
| 5 | 0.59154 | 1.59697 | 1.44641 | 0.07664 | 13.04771 | 7.91152 |
| 6 | 0.80600 | 1.17851 | 0.85422 | 0.08485 | 11.78511 | 5.69296 |

For any target vector q, the variance divided by σ² is qᵀ(AᵀA)⁻¹q. Taking q along y or along the missing lamp measures two different projections of the same uncertainty. Across folds the uneven case gives Y between 10.26 and 13.05 while P spans 0.82 to 7.91. A single omitted-light score gives little information about errors perpendicular to that light.

Run `python staf/sensitivity.py`. The code computes prediction weights by singular value decomposition and checks both variances independently with exact arithmetic. Adding q as a row multiplies the Gram determinant by one plus the scaled variance. Expanding by squared three-row determinants, the increase is the sum over triples containing the new row. Scaling both the design and the query by 25 cancels in this ratio.

This calculation assumes linear observations with fixed visibility and no clipping after noise. The noise multipliers are hypothetical. No rock images, calibrated noise, neural estimates or roughness measurements enter the test.

[Losing another observation](LostLight.md) can reverse which missing light matters most for prediction and lateral uncertainty.

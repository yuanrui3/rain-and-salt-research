# Does the height limit survive normalization?

**Yes on this trace.** The best slope fit could have lost the normal comparison simply because it minimized the wrong error. We therefore bounded the normal error of **every** height texture using the same grid decoder, including a texture optimized directly for normals.

This is a retrospective extension of [the original study](Results.md). Its [protocol](Plan.md) made no claim about optimal normal error. The new calculation uses the same scores, normals and bytes. The [argument and checks](NormalPlan.md) require the target normals to face sufficiently far upwards. Reconstructed normals may be arbitrarily close to horizontal.

| Analytic stamp | Edges | Lower bound for any height | Upper bound for Direct | Normal error at the best slope fit |
|---|---|---:|---:|---:|
| 12 s | outgoing | 0.004738139 | 0.001715227 | 0.005670901 |
| 12 s | incoming | 0.003781794 | 0.001715227 | 0.004454857 |
| 8 s | outgoing | 0.005669946 | 0.001919068 | 0.006893189 |
| 8 s | incoming | 0.005244578 | 0.001919068 | 0.006331261 |

Values are RMS Euclidean distances between unit normals. These are dimensionless chord lengths, without the factor of 1,000 used in the earlier table. The last column is a measured error for one particular texture. Only the first two numerical columns are bounds.

For each of three materials, both assignments and each of six nonzero times, the height lower bound exceeded the Direct upper bound. The other 18 comparisons were unresolved by this inequality. At those times the action effect was zero and both methods reproduced it. These are repeated calculations on one synthetic patch. They provide no evidence of visibility or a typical compression ratio.

## Why an error in slopes survives

A very steep slope change can correspond to a small change in direction. A lower bound that treats both normals as nearly vertical would silently exclude such decoders. Instead, if a candidate has small overall normal error, its worst individual normal error cannot exceed √221 times that RMS. This limits how close any reconstruction can come to horizontal when all target vertical components exceed 0.95. If the candidate already has large error, no tilt restriction is needed. Combining those cases gives the [inequality](NormalPlan.md#argument).

As a check on the need for that step, compare a vertical target with a predicted normal (4/5, 0, 3/5). Their squared distance is 4/5 while the squared slope change is 16/9. Replacing both vertical components by a lower bound of 0.95 would wrongly require a squared distance of at least 0.95⁴ × 16/9.

## Verifying finite inputs

The [first calculation](normal_bound.py) uses rational arithmetic on the reported slope errors with a rounding allowance. It checks the cross product identity on 369 rational pairs. We then checked the numerical inputs independently. The [certificate](certificate.py) treats each replayed binary64 triplet as an exact direction and the Direct bytes as fixed.

* **Any height.** Generate integer weights w on edges by combining square loops. Verify zero net flow at each vertex. Then w · Dh = 0 for every height h. By Cauchy–Schwarz, the slope RMS is at least |w · e| / (√412 ‖w‖) for change e and nonzero w. Round the slope components outwards according to the sign of each weight and compare squared quantities using integers. Numerical linear algebra proposes the weights. Their validity does not require an accurate solve.
* **Direct.** Recover each peak and signed code as an exact fraction and add the decoded slopes to the undisturbed slopes. Compute the squared cosine between the reconstruction and target as a rational number. Verify positive dot product, round the cosine down with an integer square root and bound the squared chord by 2 × (1 − lower cosine). Sum before comparing against the squared RMS threshold.

Both endpoint checks passed on [all 54 cases](normal_bound.txt). This certifies the comparison on the replayed finite inputs. It does not certify ideal unrounded wave functions, a different grid, a shader that modifies the gradients or a decoder with access to arbitrary extra features.

Run `python -B hodge/normal_bound.py` and `python -B hodge/certificate.py` at the repository root. The [table check](test_normal_bound.py) runs with `python -B hodge/test_normal_bound.py`.

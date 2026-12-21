# When is the sphere constraint informative?

The [circle interval](ErrorCircle.md) uses the fact that both normals have length one. This note explains when it can improve on Cauchy–Schwarz. It is a separate mathematical calculation on invented inputs. It makes no assumption about the size of the normals' tilt in the recorded experiment.

## A change of decision

The true flagged endpoint is k = (0, 0, 1) and its reconstruction is (3/5, 0, 4/5). The other decoded normal is m = k. Suppose the unflagged original lies at chord distance r = 1/3 from m. Thus its vertical component is 17/18. Define e as the first reconstruction minus k. Then ‖e‖² = 2/5. Write Δ for corrected minus raw squared error in the signed response.

| Information used | Upper bound on Δ | Approximation |
|---|---:|---:|
| Error lengths only | −2/5 + 2√(2/5)/3 | +0.02164 |
| Lengths and unit normals | −19/45 + √35/15 | −0.02782 |

The second inequality proves that the correction helps for every allowed direction of the hidden error. The first leaves the decision open. The example tests the geometry in isolation. It need not be produced by the recorded compressor.

## A sharp limit near the pole

Take a nonzero e and positive r. Write β = arcsin((e·m)/‖e‖) and η = arcsin(r/2). Let L and U be the length-only and circle upper bounds on Δ. Direct substitution into the [formula](ErrorCircle.md) gives

> (L − U) / (2r ‖e‖) = 1 − cos(β − η).

Indeed the circle's largest possible cross term divided by 2r ‖e‖ is sin β sin η + cos β cos η. The denominator is the length-only allowance for the cross term. This ratio does not measure a relative change in the total error or its bound. If e or r vanishes, the two bounds coincide.

Suppose all original and decoded normals are within angle A of the upward pole, with 0 < A ≤ π/3. Then

> 0 ≤ (L − U) / (2r ‖e‖) ≤ 1 − cos(5A/2).

To see this, let the first decoded normal have tilt α. Projecting its difference from the pole onto the pole gives cos α − 1. Dividing by the chord length 2 sin(α/2) shows that the direction of e lies α/2 below horizontal. Tilting m away from the pole by at most A changes its angle to e by at most A. Hence |β| ≤ 3A/2. The two unflagged normals are at most 2A apart, so η ≤ A. The claim follows from monotonicity of 1 − cos on [0, π].

For equality choose the first reconstruction (sin A, 0, cos A), the other reconstruction (−sin A, 0, cos A), and the unflagged original (sin A, 0, cos A). Then β = −3A/2 and η = A. This proves sharpness for the difference between the two stated bounds. Neither bound uses the tilt restriction as an extra input.

At a maximum tilt of five degrees, the circle can remove at most 1 − cos(12.5°), about 2.37%, of the length-only cross-term allowance. Even a small tightening can change the decision when the upper bound is close to zero. The statement also bounds the summed tightening if every single flag satisfies the same restriction, by weighting with 2r ‖e‖.

Run `python hodge/test_circle_gain.py` to check the example, near-pole cases and the equality construction.

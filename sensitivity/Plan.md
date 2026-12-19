# Can full rank hide an unmeasurable change in the material?

## Scope

The [drying screen](../drying/README.md) checked independence of five derivative columns. A [separate clipping example](../staf/Geometry.md) showed how a valid geometric direction can disappear from a measurement. Here we test the strength of a signed change after allowing two unknown brightness terms to vary. This exploratory design uses invented data only. We know the previous rank results. Freeze the choices below before computing new scores. Do not inspect any archive, protected group or engine output.

## Inputs

Use only the fourth camera of the synthetic [fixture](../drying/test_screen.py), once per layout. Do not count repeated scan records. Use the full noncoplanar layout, the planar layout and the constant-angle ring. Add two controls on the full layout. In Masked a known opaque screen blocks the final four lights. Exclude them independently of the response. In Noisy retain those same four with ten times the standard deviation of the other lights. These are idealized visibility and measurement controls. Do not infer clipped support from the targets.

Use the original model with n = normalize(x,y,1), h = normalize(L+V) and I = (n · L)(d + a(n · h)^p). Evaluate at d = 0.3, a = 0.5, x = y = 0, p in {4,16,64}. The light and view directions are fixed. Use independent synthetic intensity noise with per-branch standard deviation σ in {0.001,0.01}. A difference of two independent readings has standard deviation √2 σ, including any row multiplier. No random draws or inferred camera precision.

## Signed contrasts

Whiten each row of the analytic Jacobian by dividing by that difference standard deviation. Let A contain the d and a columns. Scale the log p, x and y columns by (0.1,0.01,0.01) respectively to form B. These are declared contrast units. A unit vector in these coordinates specifies the difference between two branches, not the offset of each branch. The exponents have no calibrated conversion to game roughness.

Record the earlier unweighted five-column rank rule and the number of retained rows. Remove the column space of A from B by orthogonal projection. Use a relative singular-value cutoff of 1e-10 for the amplitude space. Report that rank and the three singular values of the projected design. Also report the smallest singular value before removing brightness. Use 1e-10 times the largest singular value of the combined whitened scaled design as a common cutoff for the projected rank and numerical zeros.

The primary diagnostic is the smallest projected singular value, the weakest whitened signal over all unit contrasts after linear brightness compensation. Call it unresolved if projected rank is below three. With full projected rank, call it weak if below one and strong otherwise. This is an illustrative signal length, with no probability or perceptual interpretation. Tabulate every cell and whether removing brightness changes the one-unit decision. Include a control with one unconstrained independent multiplicative gain per retained reading. Its response derivatives should span every row, leaving zero projected sensitivity.

## Finite check and verification

For full projected rank with a unique smallest singular value (gap over 1e-8 times the largest), take its unit right singular vector. Fix the sign by making the largest absolute coordinate positive, using the first on ties. At fractions 1 and 0.01 of this contrast, place the two shape vectors symmetrically around the base and hold mean brightness fixed. Refit just the brightness difference by linear least squares using the mean of the two endpoint amplitude designs. Report the whitened residual norm divided by the fraction. Report any negative endpoint amplitudes and do not clip. Omit this directional check for a null space or repeated minimum. This checks one local direction and does not search for a nonlinear minimum.

Verify the derivatives against scalar central differences at 1e-6 within 1e-7 absolute error. Verify projection with direct least squares and an independent orthogonal complement, including the single-rank amplitude case. Compare the finite fit with direct scalar evaluation. Check unit invariance, permutation, noise scaling, masked versus planar equality, and the independent-gain null. Use a relative and absolute tolerance of 1e-8 unless a specific tolerance is stated. Report any finite change in the one-unit decision. Withhold interpretation on a verification failure. No model ranking or generalization test.

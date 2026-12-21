# A lighting control that preserves the ranking of normal maps

Is there a lighting test where the ordering by signed normal error **must** survive? Here is a construction for an ideal diffuse material. It also illustrates why the numerical gain from a normal comparison cannot simply be reported as a gain after arbitrary lighting.

This is a separate mathematical control for the [paired illumination experiment](PairLighting.md). We use invented surfaces only. We keep its fixed lamp groups, roughness, scores and acceptance rule unchanged.

## A sufficient condition

Use unit illumination directions lᵢ and nonnegative weights wᵢ summing to one. Consider the scalar signal max(0, lᵢ·n) for a unit normal n. Assume that all the original and predicted normals are front-lit or tangent under every lamp. At one site let x be the error in the signed change of normal, prediction minus target, with the same order for both differences. Subtracting the two predicted signals and the two target signals gives lᵢ·x. The weighted squared error is

    Σᵢ wᵢ (lᵢ·x)² = xᵀ M x,     M = Σᵢ wᵢ lᵢ lᵢᵀ.

This also holds for a single endpoint error. If M is the identity divided by three, the intensity RMS is exactly the vector RMS divided by √3. Both methods have the same factor, so percentage reductions agree whenever the original denominator is positive. For other lamp sets the smallest and largest eigenvalues of M bound the squared ratio. If M is singular, at least one direction of vector error can be invisible to the lamps.

These identities survive any common linear spatial average applied to the signals and the vectors **before** scoring. They do not compare a spatially averaged signal with the original pointwise normal score. The order of averaging matters.

## Three lamps suffice on a cone

Take three lamps at azimuths 0°, 120° and 240°, each with horizontal radius √(2/3) and vertical component 1/√3. Their distinct pairwise dot products are 1/3 − (2/3)/2 = 0. Hence equal weights give M = I/3. Fewer than three directions cannot span all of three-dimensional space.

For any upward normal with horizontal length s, every lamp dot product is at least (√(1 − s²) − √2 s)/√3. This is nonnegative when s ≤ 1/√3. The bound is attained by a normal pointing horizontally away from one lamp. That establishes the largest circular cone around vertical with no clipping for these three directions.

## Where the argument fails

Two tilted normals with opposite y components but the same x and z produce identical responses under every lamp in the xz plane. This is true even with clipping. Conversely, a full-rank lamp set alone does not ensure proportional errors. Directional weights matter.

For a concrete ranking reversal, use those same three orthogonal lamps with weights 0.8, 0.1 and 0.1 in azimuth order. The target remains vertical and both predictions start there. Prediction A ends at (0.1, 0, √0.99) and B at (0, 0.2, √0.96). No lamp clips. The errors in the normal changes are 0.100126 and 0.201018 respectively. The weighted intensity RMS errors are 0.073104 and 0.064312. A gives the more accurate vector and B the more accurate weighted signal. Only the lamp weights changed from the equal-weight control.

Once a lamp clips on any branch the signed response need no longer be linear in the normal change. One algebraic control is to add the opposite lamp for each direction and subtract the two intensities before forming the action response. Since max(0,t) − max(0,−t) = t, the difference recovers the linear measurement for any orientation. This observation concerns **three signed differences** made from six probes. Scoring all six nonnegative signals separately gives a different measure. Some opposite directions lie below the surface, so this is an algebra check without a claim of physical access.

The actual synthetic illumination comparison includes a normal-dependent highlight modulated by roughness. These identities give no guarantee for that signal, for cast shadows, for changes in reflectance or for a human observer. [The checks](test_diffuse_control.py) use synthetic examples and require no replay data.

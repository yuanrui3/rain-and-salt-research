# What one additional lighting measurement can tell us

This is a mathematical control for the local ambiguity in the [circle experiment](CircleResults.md). It changes no study, uses no captured data and assumes access to an original surface and a known angle. It is a statement about measurement geometry, with no claim to a practical lamp rig or to novelty.

## Measuring the missing projection

At a site with one flagged branch, e is the decoded normal minus the original on that branch. On the other branch the same error is f = m − n. We know e, the unit reconstruction m and the angle θ between m and the unknown unit original n. For 0 < θ < π/2 write

    a = e·m,    p = e − a m,    h = 1 − cos θ.
    Δ = ‖f‖² − ‖e − f‖² = 2 a h + 2 p·f − ‖e‖².

Here Δ is the change in squared error of the signed action response when we remove e. If p vanishes the answer follows from the angle alone. Otherwise put t = p / ‖p‖. A lamp directed along t would lose half the circle to diffuse clipping. Tilt it toward m just enough to bring the entire circle into the lit hemisphere.

    L = sin θ m + cos θ t
    I = max(0, L·n)
    Δ = 2 a h + 2 ‖p‖ [(sin θ − I) / cos θ − h tan θ] − ‖e‖².

Indeed n = cos θ m + sin θ u for a unit u perpendicular to m. Then L·n = sin θ cos θ (1 + t·u) ≥ 0. The measured scalar gives L·f = sin θ − I. Subtract the axial part and divide by cos θ to recover t·f.

## Why this tilt

Among single unit lamps recovering the exact value for every possible n, the choice above maximizes sensitivity to t·n under ideal diffuse shading with known unit albedo. A negative dot product at any point would hide an open arc behind a constant zero reading. The nonconstant target varies on every such arc. Thus the lamp must have nonnegative response everywhere. Its tangent component must also be parallel to t up to sign. Otherwise reflection about that component within the tangent plane preserves the reading and changes the target for some points. A purely axial lamp gives no directional information.

For axial coefficient c and tangent magnitude d, full illumination requires c cos θ ≥ d sin θ. Since c² + d² = 1, we have d ≤ cos θ, attained above. A bounded scalar error ε therefore produces absolute error at most 2 ‖p‖ ε / cos θ in Δ. The sign is certified only when the estimated magnitude exceeds this allowance. The factor deteriorates as θ approaches a right angle. At zero angle the normal is already known. The argument does not cover a noisy angle, unknown reflectance, shadows, specular response or a fixed lamp shared by many sites.

## Independent check

From the methods root run `python3 -B hodge/test_projection.py`. The script constructs normals at 72 positions on each of 45 parameter combinations including zero angle. It compares the recovered value with direct subtraction of the two squared vector errors. Both signs occurred over 3,240 constructed cases. The maximum absolute discrepancy was below 2 × 10⁻¹⁵ in the development run. This checks arithmetic. It does not estimate how often the sign can be recovered in practice.

With additive errors of −0.001 and +0.001 applied separately after shading, 6,408 of 6,480 perturbed readings cleared the bound plus a numerical margin of 10⁻¹³. All certified signs agreed with the direct calculation. The other 72 readings remain undecided by this rule. Repeated orientations and degenerate circles are included. These counts are deterministic checks of the inequality, with no assumed distribution of scene conditions or sensor noise.

One distinction matters for the circle results. The adaptive measurement has access to the original normal through an extra observation. The field comparison had no such observation. It would be invalid to attribute this extra information to the archived bytes or to treat the constructed examples as decisions for the 30 unresolved sites.

# Can one pair of frost states reproduce a mean action response?

## A restriction that matters only for some losses

The [collision bound](README.md) gave one common prediction to two histories with the same arrival code. For the **mean** of two distances, returning either target already attains half the target separation. This remains feasible if a decoder must output a pair of frost states and pass them through the correct material. There is no extra cost under that loss for a decoder with access to the targets at design time.

The **larger** of two Euclidean distances has the same unrestricted optimum, but only the midpoint attains it. For targets A and B and candidate C,

    max(‖C−A‖², ‖C−B‖²) ≥ ‖A−B‖²/4 + ‖C−(A+B)/2‖².

This follows by averaging the squares. We ask whether the midpoint can be produced by one parked and one idling frost value shared by both histories and all sites. This is a representability question for a fixed material. The decoder may know the answers and may choose a separate pair for every night.

## A five-site test for the analytic surface

Use the same 64 sites, unit support and [analytic roughness](../materials/ice.py). The response vector contains the idling minus parked change in frost and the 64 changes in roughness scaled by 1/8 each. Its Euclidean norm gives the scalar channel and the mean square over material sites equal nominal weights. These weights are a diagnostic choice. Any positive weights have the same exact midpoint test.

At site j the analytic roughness at frost f ∈ [0,1] is

    rⱼ(f) = 0.09 + bⱼ f + 0.1088 f tanh(hⱼ + 1.8 f),
    hⱼ = 3.2 heightⱼ − 0.9,
    bⱼ = 0.42 + 0.0352 cⱼ,₂ sⱼ,₀.

Here c and s are the phase cosines and sines indexed from zero. The roughness correction has magnitude at most 0.90. Neither clamp changes the expression. Treat the stored binary height inputs to this real-valued formula as exact. The argument concerns the analytic equation before final floating-point rounding.

Write the two pairs of endpoint states as (a,b) and (c,d), parked first. A proposed common pair is (u,v). Form the signed measure

    μ = δ_b − δ_a + δ_d − δ_c − 2δ_v + 2δ_u.

Exact agreement on the frost response implies ∫ f dμ = 0. This removes the site-dependent linear term. Substituting tanh t = 1 − 2/(1 + exp(2t)), agreement on each roughness response then requires

    Σ_f μ({f}) f / (1 + z exp(3.6 f)) = 0,    z = exp(2hⱼ).

There are at most six distinct positive frost values. Clearing the distinct denominators produces a polynomial of degree at most five. The frost equality already supplies a root at z = 0. Five distinct heights supply five further positive roots, so the polynomial must vanish identically. At each negative pole of the original expression, evaluating the cleared polynomial isolates one numerator. Thus μ vanishes away from zero. Its total mass is zero, so it vanishes at zero too.

For μ to vanish the sum of the first two signed endpoint differences must equal twice a single difference. If u ≠ v, both input pairs must have the same parked endpoint u and idling endpoint v. If u = v, the inputs must either have zero response separately or be reversals of each other. Those cases suffice. In every other case, continuity on the compact square [0,1]² makes the minimum worst-case distance **strictly greater** than half the target separation. This proof supplies no useful lower bound on the size of that excess. It does not apply to arbitrary neural materials.

## Frozen retrospective count

Use the same 512 inspected training nights from [the arrival comparison](Plan.md). At two seconds use the original saturated eight-bit arrival code. Retain all collisions. Treat the four exported endpoint values as exact binary numbers. The primary question is whether at least one collision has a strictly unattainable midpoint by the criterion above. Report the counts for identical pairs, two zero responses, reversals and all other cases, in that mutually exclusive order. Repeat at ten seconds as a secondary check. Preserve both outcomes. Use no other weather group.

Independently verify that at least five distinct scalar heights occur on each of the four registered synthetic surfaces. Recover the analytic formula at all exported endpoints to absolute tolerance 10⁻¹². Check the collision identities against the earlier archive. For each quadruple, compare the category rule with direct cancellation of atom multiplicities, allowing the candidate to use every observed endpoint and one extra fresh value. On constructed rational fixtures verify the rational-function matrix, including its row at zero, has full column rank for one through six distinct poles and that a missing site can destroy a six-column rank certificate. Failure of this rank argument does not imply a realizable ambiguity for signed endpoint differences. These checks use no actual weather outcomes until publication.

Do not label a numerical difference visible, estimate the frequency in a broader population or infer a useful memory size. The statement distinguishes the loss and output restrictions. It leaves the earlier mean-error bound intact. Run `python -B memory/test_chord.py` on fixtures first.

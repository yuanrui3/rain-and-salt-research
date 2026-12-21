# Can the slope obstruction survive normalizing?

This is a retrospective mathematical check. The [original plan](Plan.md) concerned slope error. We have already seen [the scores](scores.txt) for both metrics. A height field that minimizes slope error might be suboptimal for the normals after normalization. Its measured normal error alone cannot rule out a different height field. We retain exactly the same targets, reconstructions and two stencils.

## Statement

Use Euclidean distance on unit normals. Let V count sites and M count observed edge components. Let S be the smallest RMS slope error per edge among height differences, with the original unmarked slopes supplied. Every reconstructed site has an upward normal. Suppose the target normals have vertical component at least z > 0. There is no assumed uniform lower bound on the vertical component of the predicted normals.

For any height texture, write E for the RMS distance between the reconstructed and target normals over sites. With A = √(M/V) S, we claim

    E ≥ A z² / (1 + √V A z).

This lower bound need not be sharp. In particular the slope minimizer need not minimize normal error.

## Argument

For two slopes p and q, the corresponding normals are u = (−p,1) / ‖(−p,1)‖ and v = (−q,1) / ‖(−q,1)‖. Because the vectors have unit length,

    ‖u − v‖² = ‖u × v‖² + (1 − u·v)²
             ≥ (u_z v_z)² ‖p − q‖².

The last expression keeps just the horizontal components of the cross product. No small-angle approximation is required. Any one chord length is at most √V E. Therefore v_z ≥ z − √V E if u is the target. When this is positive, squaring and summing the inequalities gives E ≥ z(z − √V E) A. Each observed edge contributes exactly once to a site's slope discrepancy. Any omitted border components only increase the full slope discrepancy. Rearranging gives the bound. When √V E ≥ z the bound already follows because its right side is smaller than z/√V.

This uses the fact that the slopes of the **reconstructed normals** differ from the unstamped slopes by height differences on the observed edges. A renderer that subsequently changes those slopes is outside the argument. The bound does not apply to arbitrary scalar latent codes, photographs or perceptual quality.

## Checks and decision

Apply the inequality to all existing score rows. Do not pick a different vertical threshold by material, assignment or time. In the [analytic](../contact/reference.py), [table](../lookup/trial.py) and [neural](../materials/ice.py) paths, each slope has absolute value at most 0.14 × 1.5 as long as the envelope is at most one. Thus z = 0.95 is conservative because 0.95² (1 + 2 × 0.21²) < 1. Verify on the original targets. Use V = 221 and M = 412. For reproducible lower bounds round √(M/V) down to 1.365 and √V up to 15. The expression increases in A and decreases in the denominator coefficient √V. Subtract 10⁻¹² from the printed slope floor, clipping at zero, and add 10⁻¹² to the Direct normal error. These allowances cover printed rounding. The archived slope values come from numerical projection. The independent check below verifies the endpoints.

Report a separation only when the conservative lower bound strictly exceeds the enlarged Direct error. Otherwise record unresolved, including every zero case. Check both measured height reconstructions against the bound and independently test the implied inequality by squaring with the actual counts. Exercise the cross product step on rational unit directions including steep predictions, and include an example where assuming equal vertical lower bounds for target and prediction would give a false result. No refit, new trajectory or change to the original criteria.

## Independent finite-input check

After computing the numerical bounds, test their sensitivity to floating-point projection. Treat the replayed binary64 normals as exact directions, normalizing them by their lengths. Use the exact stored Direct peaks and codes. Check each proposed slope lower endpoint with an integer circulation witness orthogonal to all gradients. Compute a conservative upper bound on the Direct chord RMS by integer square roots. Demand that both endpoints used above are conservative for every case. A failure withdraws the corresponding numerical certificate. This verifies arithmetic on these directions and streams only. No claims about ideal real-valued trigonometric evaluations.

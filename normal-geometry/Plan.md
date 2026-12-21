# Does the normal ranking depend on how two tilts are compared?

## Frozen question

The [pond experiment](../penalties/Plan.md) compared two training weights on 164 previously inspected synthetic storm pairs. In the common surface frame the higher weight increased normal drift with eight-bit frost. We ask whether it also increases drift when comparing the signed rotations **within the geometry of unit normals**. The original endpoint remains the three-dimensional score. This is a sensitivity analysis of an already known ranking. Publish this plan before computing the new metrics on the fitted fields.

Use the same two fits (main and both), all 16 fixed sites, both weather orders and both update schedules. Keep the reference mask, all clear and unchanged sites, the original four folds and all fitting settings. No new fitting decisions or reserved groups. The primary comparison uses all 164 pairs and eight-bit frost. Repeat with continuous frost and omit pair 30 from scoring alone for each precision. Report each of the four comparisons separately. No adjustment of material, arm, path, weighting, cutoff or hypothesis after the new scores.

## Three distances for the same four observations

At a site on one schedule let u and v be the wet-first and dry-first unit normals. Define

    p = (u+v)/‖u+v‖,    x = u−v,    h = ‖x‖,    θ = 2 atan2(h, ‖u+v‖).
    X = θ x/h if h > 0, otherwise zero.

The signed chord x is tangent to the sphere at p. The signed arc X is tangent there too and has length equal to the angle in radians. It points from dry toward wet. Using the midpoint treats both orders symmetrically. Swapping the two orders negates both vectors. A scalar angle alone would discard direction.

Use p,x,X for the early schedule and q,y,Y for the late one. Transport a tangent vector z from p to q along the shorter great circle by

    T(z) = z − (z·q)(p+q)/(1+p·q).

The compared distances are E = ‖x−y‖ in the shared surface frame, C = ‖T(x)−y‖ for the transported chord and A = ‖T(X)−Y‖ for the transported arc. Compute RMS across all sites and pairs, giving each site in each pair equal weight. The first comparison changes alignment, the second changes length. Report all three values per fit. The hypothesis concerns A. A moving normal can change a light measurement in the fixed frame even if transport removes that change. Neither convention measures human sensitivity.

## A certificate from the original distance

Use the [geometric bounds](README.md) per site and pair. Define

    B = 2 |(x·q)(y·p)| / (1+p·q),
    L² = max(0, E²−B),
    U² = (E²+B) / (1−max(‖x‖,‖y‖)²/4).

Take square roots of the means of L² and U² to enclose RMS arc drift. Test whether the two intervals already force the ranking. The bound uses the endpoint directions, not just the published E summary. Do not substitute a signed correction for B when evaluating this certificate. Retain inconclusive intervals. Check the exact signed identity and enclosure against the actual distances before using them.

## Numerical and reference checks

Recover the primary normals from the two existing paths. One uses the observed inputs and mask in [stages.py](../penalties/stages.py) with its separate network evaluation. The other uses [verify_stages.py](../penalties/verify_stages.py) and the ordinary material evaluator. Verify the 164 row identities, fold membership, index 30 in fold 3, byte inputs and reference coverage. Require the normals to agree to 10⁻¹² in absolute component error. Require positive vertical components and unit lengths within 10⁻¹². With these materials all shortest paths are unique. Reject a singular sum or a nonpositive denominator. Never discard a failing site.

Independently compute the second path with the rotation about p × q that maps p to q and angle atan2(‖u × v‖,u·v). Use identity rotation for coincident midpoints. Check tangency and preservation of chord length to 10⁻¹² absolute. Check the signed identity and both bounds pointwise to 10⁻¹² absolute in squared units. Compare all three distances across paths to 10⁻¹¹ absolute, all five RMS values to 10⁻¹² and E to the [published stage rows](../penalties/stages.txt) to 10⁻¹². Require agreement on the direction of each comparison. Fail interpretation on any failed check. Use invented cases first, including zero contrast, equal midpoint, reversed direction, common rotation, an approach to antipodal inputs and a ranking reversal.

Publish both arithmetic paths, retaining all four comparisons even on a failed check. On a discrepancy, report the failure and withhold the affected interpretation. For each precision and subset report the higher-minus-lower RMS differences, direct ordering and interval decision. Differences of magnitude at most 10⁻¹² are numerical ties. A certificate requires separated intervals by more than 10⁻¹². A positive primary arc difference supports the stated hypothesis on these inputs. Zero or a negative value defeats strict increase. Interval overlap only defeats certification. The study does not change the original result, establish an advantage in a game, or test unseen storms.

# When can the drying diameters alone order roughness errors?

The [interval containment rule](PositionRisk.md) left [65 comparisons unresolved](RiskResults.md). Those outcomes and the underlying diameters are known. Keep that table unchanged. Here we derive a separate sufficient condition using the limited curvature of this particular material. It does not hold for arbitrary monotone maps.

**Claim.** On this drying path, if the larger feasible diameter is at least 3/2 times the smaller and strictly positive, the corresponding worst-case RMS roughness error is strictly larger. The factor is a conservative bound, with no optimality claim.

## A uniform derivative ratio

At an upper contact site put q = 1.8z and h = 1.8d, where z is the unstamped depth and d is the fixed depth added by contact. Along the path, q ranges within [0, 0.45], h is 0.45 or 0.9, and the total span of q is at most 1.8 × 9/256. The stamp adds 0.5 mm on the right and half that after washing on the left. The four-second losses range from zero to 9/256 and 8/256 mm, respectively. With a fixed phase term k define

    A = tanh(k+q),   B = tanh(k+q+h),   C = B−A,   V = 1−B²,
    K = 1−q(A+B),    H = CK+hV.

By the [derivative identity](PositionRisk.md), the absolute derivative of signed roughness with respect to t is H times the positive constant 0.1088 |dz/dt|. We bound the ratio of H between any two points on the path.

1. The logarithmic derivatives of C and V with respect to q are −(A+B) and −2B. Both have absolute value at most two. Each positive factor can therefore grow by at most exp(2L) across a gap L in q.
2. The magnitude of the derivative of K is at most two. Indeed it is the absolute value of the sum of A+q(1−A²) and B+q(1−B²). For fixed q the function x+q(1−x²) is increasing on [−1,1] and has endpoints −1 and 1.
3. The identity C/V = sinh(h) cosh(k+q+h)/cosh(k+q) gives C/V ≤ (exp(2h)−1)/2. Therefore H/C ≥ 0.1 + 2h/(exp(2h)−1) > 0.45. The last inequality holds for both values of h, using exp(0.9) < 2.5 and exp(1.8) < 6.1.

Since K is positive, moving from p to q with L = |q−p| gives

    H(q) ≤ exp(2L) [H(p) + 2L C(p)].
    H(q)/H(p) < 1.14 (1 + 0.127 / 0.45) < 3/2.

Here 2L ≤ 2 × 1.8 × 9/256 < 0.127 and exp(0.127) < 1.14. The [rational checks](test_risk_slope.py) bound these exponentials using their positive series and a geometric bound on the tail. An independent check uses exp(x) ≤ (1 − x/1024)⁻¹⁰²⁴ for these x, since exp(−x/1024) ≥ 1 − x/1024. The estimate holds independently at every changing site, for any finite phase.

## From slope to risk

For each changing coordinate i take mᵢ to be the minimum magnitude of its derivative over t in [0,1]. This minimum is positive by continuity. Put mᵢ = 0 for constant coordinates. With M the all-site RMS of this vector, M is positive. Each changing coordinate has constant derivative sign. Integrating along any interval of positive length l, its endpoint RMS distance is at least Ml and strictly below 1.5Ml. The same M works for all intervals and all reports on this path.

By the midpoint result, a positive diameter D gives minimax RMS error in [MD/2, 1.5MD/2). A zero diameter gives zero error. Comparing the two intervals proves the claim including the boundary case of ratio 3/2. All arguments concern the analytic signed roughness map under the original probe assumptions, with unrestricted output vectors. No claim follows for shading normals or other materials.

## Retrospective check

Before applying the additional rule, retain all 312 decisions from the original analysis. Use only the exact D values and the factor 3/2. On every comparison where the ratio test applies and the containment test was conclusive, require agreement. Stop on any conflict. For the original 65 unresolved comparisons give the count newly certified in either direction, with separate counts for the trivial zero-versus-positive case and the positive-versus-positive case. Give all remaining unresolved locations. Do not optimize or retune the factor. Check assignments independently by integer cross-products, including equality at the threshold and zero diameters. Keep failure to certify distinct from equality.

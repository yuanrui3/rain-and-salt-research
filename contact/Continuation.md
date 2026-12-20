# Can two histories predict the effect of a stamp after another time skip?

A probe reading admits a set S of possible drying histories. Imagine saving only its smallest and largest parameters a and b. After the user returns, apply the same known event to both histories and average the two signed response maps. When does this achieve the lowest possible worst-case error even for an observer who saved the entire set?

This analysis reuses all [260 synthetic reports](admissible.txt), including singletons, gaps and isolated points. Their [earlier roughness outcomes](AdmissibleResults.md) and the analytic material are known. The observations were selected for large ambiguity. They do not form a new test sample. Use the exact rational intervals in column five. The parameter t allocates past drying between the left and right zones. It does not measure elapsed time.

## Known events

Use both films at 12 seconds on the [same 221 registered sites](Position.md), including sites where neither branch is wet. Take a one-second skip with the following alternative events, each identical across all histories and both branches. Depths in the table use units of 1/256 mm. Remove the indicated amount, floor each site at zero and multiply by the retained fraction. No flow or new observation occurs.

| Name | Removal | Retained fraction | Reason |
|---|---:|---:|---|
| Dry | 16 | 1 | Original one-second rate |
| Hold | 0 | 1 | No change |
| Wash | 0 | 1/2 on x ≤ 0, 1 elsewhere | Repeat the earlier wash |
| Left | 28 | 1 | Midpoint of the unstamped upper left depth range |
| Right | 119/2 | 1 | Midpoint of the unstamped upper right depth range |
| Clear | 0 | 0 | Full removal |

The primary comparison uses Dry and all 13 Levels reports at error 1/256 mm per reading. Report all other combinations separately as sensitivity checks. The two midpoint removals deliberately place a drying transition inside the path. No frequency or forecast calibration is implied.

## What to predict

Compute stamped minus unstamped unit normals, without normalizing their difference. Stack the three components across sites to form F(t). Use Euclidean distance divided by √221. Predictors may output arbitrary signed maps. They know the starting films, history family, material and event. A history parameter here is an exact real value. No bit budget or comparison with learned memory is implied.

For each report consider the actual set S and its interval hull [a,b]. The endpoint prediction is M = (F(a)+F(b))/2. Any constant prediction incurs worst-case error at least R = ‖F(b)−F(a)‖/2. The two closed balls of radius R around the endpoints intersect only at M, including when R = 0. Thus the bound is attainable if and only if, for every allowed t,

    ⟨F(t)−F(a), F(b)−F(t)⟩ ≥ 0.

This inner product equals the squared half-chord minus the squared distance to M, using the same scaling on both terms. An infeasible violation can rule out the bound on the hull alone. A certified hull violation together with a proof of attainability on S establishes a strict advantage from remembering the gaps. Failure of both bounds does not compare the two optima.

As a one-history control, save the point of S closest to (a+b)/2, breaking ties toward smaller t. After the event report the greater of its two endpoint errors. This is a lower bound on that rule's worst error. It is exact when all derivative pairs have nonnegative inner products, since the distance from a fixed point then increases away from it in either direction. Do not claim this is the best single-history rule.

## Continuous certificate

Over [a,b], a sufficient condition is that F′(u) and F′(v) have nonnegative inner product almost everywhere on the square. Integrate over [a,t] × [t,b]. Clipping and the material functions are Lipschitz on this compact path. Derivatives at isolated kinks need no convention.

1. Use the [scalar wave formula](reference.py) with decimal coefficients interpreted exactly. To remove platform variation, take the four phase constants and the angular multiplier as the exact binary values below in order. Enclose sine and cosine by Taylor bounds after argument reduction by powers of two. Check agreement with the original floating implementation independently.
2. Use the [dyadic interval operations](enclose.py) with outward rounding. Split [0,1] into 16 equal closed pieces, adding every exact depth clipping point. Enclose derivatives separately in each piece. Include both possible derivatives when a material clamp straddles a threshold. Use the pieces intersecting (a,b) in positive length. Certify the hull if every pair of derivative boxes has nonnegative lower dot product. A singleton, a known constant map or a set containing only its endpoints is immediate on that set.
3. If the derivative check is inconclusive, check the inner product directly at all component endpoints, component midpoints, gap midpoints and multiples of 1/32 in [a,b]. Use exact membership. A strictly negative upper bound proves failure for the corresponding set. Keep all remaining cases unresolved. A finite scan cannot prove attainability. No refinement after inspecting outcomes.

```
0x1.4fc41aef79335p+2
0x1.dfc6f79aa9829p+1
0x1.d0a29ce72e030p+0
0x1.145980d6c374bp-2
0x1.921fb54442d18p+2
```

Report counts by event for the full archive and separately for the primary group, with per-report decisions for both sets, R and the one-history endpoint error. Compare the latter to R at an absolute threshold of 10⁻⁹ RMS. Require enclosing bounds to decide the threshold or report uncertainty. Report absolute maxima, avoiding ratios at zero. A feasible negative witness falsifies endpoint sufficiency for that observation. A hull certificate proves sufficiency for every subset retaining the extremes. Neither result applies automatically to a later measurement, another action or a different shader.

## Controls and checks

Signed roughness is an analytic control. Let z be unstamped depth in millimetres, d the fixed nonnegative stamp excess, l the new removal and p the retained fraction. The new depths are p max(0,z−l) and p max(0,z+d−l). At a varying site the roughness difference is zero when both films vanish. With one wet branch it is nondecreasing in z by [monotonicity](RoughnessBound.md). With both wet apply the [derivative identity](PositionRisk.md) to the new base depth at most 0.25 and excess pd, treating pd = 0 separately. Continuity joins the pieces. Since z is affine in t, every site remains monotone in its own direction. Therefore the two extremes always suffice for unrestricted roughness under these events.

For an exact toy check let F(t) = (2t, 4ht(1−t)) on [0,1]. With u = 4t(1−t) the inner product is u(1−h²u). Its minimum on the interval is min(0,1−h²) by concavity in u. At h = 1 the endpoint derivatives have negative inner product despite a valid bound. At h = 2, S = {0,1} has radius 1 but the hull contains points (1,2) and (0,0) at distance √5. Run `python -B contact/test_enclose.py` for [rational checks](test_enclose.py).

Before accepting results, independently reconstruct the depths and normal maps with the original scalar implementation at all multiples of 1/32, report extremes and control points. Check every endpoint error and negative witness, compare analytic derivatives at smooth interior points against an independent differentiation, and audit the pairwise lower bounds from the component intervals. Require absolute agreement within 10⁻¹⁰ for map components and errors and 10⁻⁷ for derivatives. Verify the roughness control on the same grid. Test reversed signs, dropped clipping and corrupted decisions. Stop on disagreement. Keep all reports, including failures and unresolved cases.

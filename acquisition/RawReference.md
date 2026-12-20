# What if the reference reading is uncertain too?

The [alignment example](Phase.md) assumes the reference coefficient is exact. Here both measured coefficients can move inside specified disks **before** the division. We can still decide whether a stable reference resolves the sign of a change. The calculation requires one scalar maximization. It also distinguishes a disagreement with the error model from an unresolved sign.

## Raw measurements at one visit

Let T and R be nonzero complex centers for the target and reference, with absolute error radii e and f. Write t = |T| and r = |R|. Assume e < t and f < r. We require

    (e/t)² + (f/r)² < 1.

Both raw disks are closed. All combinations of raw errors across target, reference and visits are allowed. As in the previous example, the reference surface response is stable. The measured reference coefficient can change with illumination. The calculation imposes no other constraints on illumination or target amplitude. Independent physical limits on either could narrow the feasible set. Both patches must receive the same nonzero lighting harmonic at each visit, with common gain. A changing gain ratio, different shadowing or unknown reference aging breaks this interpretation.

The unknown true quotient q is feasible exactly when

    |T − qR| ≤ e + |q| f.

Indeed, the target disk must meet the reference disk after multiplication by q. Their center distance cannot exceed the sum of their radii. The reference disk excludes zero, so a common point furnishes a valid ratio. A display multiplier such as 64 can be included by scaling T and e together.

Write x = log |q|. Its domain is the closed interval

    log((t−e)/(r+f)) ≤ x ≤ log((t+e)/(r−f)).

For any x in this interval the possible phases form an arc centered on arg(T/R) with half-width

    w(x) = arccos( [(r²−f²) exp(x) + (t²−e²) exp(−x) − 2ef] / (2tr) ).

This follows by squaring the disk condition. The argument is at most one on the domain. Its minimum is positive because (r²−f²)(t²−e²) > e²f² under the stated noise bound. It is convex in x. On this range arccos is decreasing and concave, so w is concave. Its maximum occurs at

    x* = (1/2) log((t²−e²)/(r²−f²)).

A noiseless measurement has a singleton interval and zero angular width.

## Two visits and an unknown alignment

Let α be the shorter circular distance between the two measured phase centers. Let β in [0,π] bound the shorter phase change allowed by frame alignment. For harmonic order n and physical rotation change at most δ, take β = min(π,nδ). The absolute phase is unrestricted. At log magnitudes x and y, the minimum angular distance between the two feasible arcs is max(0, α − w₀(x) − w₁(y)). A pair is possible exactly when

    w₀(x) + w₁(y) ≥ α − β.

This is a convex set in the rectangle of log magnitudes. It includes its boundary. Three tests suffice.

1. Evaluate the left side at the two separate width maxima. If it falls short, the assumed measurement and alignment bounds are inconsistent.
2. Otherwise, restrict to x = y and the intersection of the log intervals. A tie is possible if this intersection is nonempty and the maximum of w₀(x) + w₁(x) there reaches the threshold. This is a concave scalar maximization. A tie precludes a guaranteed strict sign. Tangency alone need not allow both signs.
3. If a tie is impossible, the entire feasible set lies strictly on one side of the diagonal. A line segment joining opposite signs would cross it. The sign is therefore the sign of x₁* − x₀*.

This uses a common unknown phase relationship. Independently adjusting the two frames amounts to allowing β = π. Measuring more directions cannot substitute for an unsupported alignment bound. The derivation concerns one angular mode of the circular example. It makes no general claim about recovery of a full reflectance function.

## How small an error matters in the example?

Return to the two displayed centers (40,0) and (41,9/5) from the alignment example. Take these as target readings after scaling by 64, both target errors at most one and both reference centers equal to 1. Require a shared orientation (β = 0). Keep the target error fixed and change only f.

* **Reference error at most 0.05%.** Any feasible magnitude is bounded by 43/(1−f) since both target magnitudes are below 42. Each quotient therefore lies within 1 + 43f/(1−f) of its nominal center. Twice this radius is smaller than the center separation √(1 + (9/5)²). A tie is impossible. The strict increase from the exact-reference calculation is still feasible, so convexity forces it for every admissible pair.
* **Reference error at most 0.1%.** The midpoint (40.5,0.9) and that point scaled by either 0.9999 or 1.0001 are all within 1.04 of each center. All three have magnitude greater than 40. Thus each satisfies both raw disk tests. They lie on one ray, so a tie, a decrease and an increase are all possible without any change of alignment.

These two examples were selected after exploring the artificial readings. They give a bracket for the loss of a guaranteed sign under independent reference errors. We did not estimate a sensor precision requirement.

## Reproduction

For m = exp(x), let L and H denote the minimum and maximum feasible magnitudes. The implementation uses

    4mtr sin²(w/2) = (r²−f²)(m−L)(H−m).

Both factors involving m vanish at their respective endpoints. This avoids subtracting a cosine very close to one from one.

Run `python acquisition/test_raw_reference.py`. The [numerical routine](raw_reference.py) evaluates widths using a factored half-angle identity, searches the diagonal by interval reduction and reports a boundary outcome near a decision threshold. That tolerance is a numerical precaution. It supplies no calibrated uncertainty. The two example decisions above have separate rational checks. We also recover the earlier exact-reference angle, test raw disk membership on both sides of arc endpoints and compare the scalar maximum with a dense grid on invented readings.

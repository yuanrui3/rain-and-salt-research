# Does less uncertainty about drying imply less uncertainty about roughness?

The [position study](PositionResults.md) measured the largest separation D of two indistinguishable histories. Its results are known. This follow-up asks when the ordering of reports is guaranteed to survive conversion to **worst-case RMS error in the signed roughness map**. Use the same 221 sites, exact probe assumptions and continuous drying path. No new surfaces or error settings enter the analysis.

## A monotone map in both zones

Let F(t) be stamped minus unstamped roughness at each site. At every upper contact site the two remaining depths are z and z + d with d fixed and positive. The [material formula](RoughnessBound.md) gives a constant plus 0.1088 times g(z+d) − g(z), where g(z) = z tanh(k + 1.8z) and k is fixed by the site. All other sites have constant responses as t varies.

We can establish the sign even on the right, where the earlier [convexity argument](SharedDepth.md) for the left need not apply throughout the range. Set A = tanh(k + 1.8z), B = tanh(k + 1.8(z+d)). Then

    g′(z+d) − g′(z)
      = (B−A) [1 − 1.8z(A+B)] + 1.8d(1−B²).

Here z is the unstamped depth, at most 0.25 mm. The bracket is at least 0.1, B exceeds A and |B| < 1. Thus the signed response strictly increases with the common depth. It strictly decreases with t at the upper left contact sites and strictly increases at the upper right contact sites. This proof covers continuous t. It explains the previously observed increases on the right after the fact.

## What an optimal prediction can achieve

For any attainable report y let a and b be the smallest and largest feasible t. They exist because the shift choices are finite and each has closed constraints on [0,1]. The set need not be connected. Every coordinate of F(t) lies between its two endpoint values. Predicting the vector [F(a)+F(b)]/2 therefore incurs at most half the RMS distance between F(a) and F(b). The triangle inequality gives the matching lower bound on one of these two histories.

This statement allows an arbitrary response vector. It need not be the response at a single physical depth. Constraining the prediction to the material curve would change the problem. Normals and shaded pixels need separate arguments.

The minimax error over all reports is half the largest RMS distance between outputs from indistinguishable histories. A maximum exists by compactness of the feasible history pairs. Extending an interval strictly at either end strictly increases its endpoint distance, by coordinatewise monotonicity and the presence of at least one strictly changing site. The length alone generally does not determine that distance.

## A sufficient comparison using only the recorded diameters and probe slopes

For report type B let w be the largest guaranteed width from keeping the shift choice identical across two candidate histories. For each allowed shift choice with report components of slopes mⱼ and error radii rⱼ, use the minimum of 1 and all 2rⱼ/|mⱼ| for nonzero slopes. Take the maximum across choices. Any interval of length at most w is feasible for some shared report of B. This follows by overlapping the component error intervals. For the two-level report the errors in the two components are independently bounded.

* If D of A is smaller than w of B, every feasible interval of A is contained in a strictly longer feasible interval of B within [0,1]. Thus A has strictly lower minimax roughness error.
* The same conclusion holds when D of B is 1 and D of A is smaller. The entire path is then feasible at its two endpoints for B.
* Equal D proves equal risk when both D values are 1 or each equals its own w. In the latter case both reports admit exactly the same feasible pairs of histories.
* Otherwise leave the order unresolved by this check. A failure to certify a direction cannot be counted as a reversal or tie.

## Verification fixed before applying the rule

Check all six comparisons, four error bounds and thirteen positions in [the published table](position.txt). Give the primary Change versus Final result at e = 1 first. Report strict improvements, certified ties, strict worsenings and unresolved cases separately, including the exact locations of every unresolved case. Never replace a missing decision by the parameter ordering.

Compute w from the known left fraction p and slopes ±(9 − 17p), checking against independently reconstructed endpoint readings. Require 0 ≤ w ≤ D ≤ 1. Cross-check each sufficient comparison using feasible endpoint constructions on invented affine reports, including a zero slope, a singleton and disconnected supports. Test a nonlinear monotone counterexample where the shorter of two intervals gives a larger output distance. Check the derivative identity numerically against the original scalar roughness at all upper contact sites, and recover the known endpoint separation from [the common-loss report](CommonResults.md). Numerical checks support the algebra without substituting for the continuous argument.

Run `python -B contact/test_position_risk.py` for the [invented checks](test_position_risk.py) on the [decision rule](position_risk.py). Apply the strict rules in both directions before declaring an unresolved case.

These are retrospective consequences for one analytic material and a worst-case criterion. They do not compare model skill, sensor quality or visible imagery.

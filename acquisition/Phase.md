# Does one stable reference patch settle the sign?

The [previous example](Angular.md) hid a lighting change inside an angular average. A second surface with stable response can cancel the lighting if both patches see the same directional signal. The angular alignment between them matters.

![Feasible readings in the fourth harmonic plane. At fixed alignment the two disks are disjoint. A small rotation brings them into contact and a larger correction permits both orderings.](phase.svg)

[Mahajan, Ramamoorthi and Curless](https://grail.cs.washington.edu/wp-content/uploads/2015/08/mahajan2007.pdf#page=1) analyze frequency-domain identities, including transfer between two materials under shared lighting. We use that principle in a circular model and ask a narrower question about registration uncertainty. This is a constructed example. The constants were chosen to illustrate the geometry.

## Comparing two visits

Use the complex fourth harmonic of the target divided by the same harmonic on a reference patch, multiplied by 64 for display. Assume an exact, nonzero reference reading, common lighting and gain at each visit, and positive real response coefficients in aligned frames. A relative rotation of θ between the two angular frames multiplies this quotient by a phase factor with angle 4θ under our sign convention. The magnitude is 64 times the target coefficient divided by the fixed reference coefficient. Its change has the sign of the target change.

Allow each true quotient to lie anywhere in a closed disk of radius one about its measured center. Use centers U = (40,0) and V = (41,9/5). With independent unknown orientation at each visit, both disks admit radius 40.5. Either ordering is possible because that radius is strictly interior to both radial ranges.

If the angular offset stays fixed, both true quotients must lie on one ray. The points (40,1) and (41,41/40) give a feasible shared direction. The centers are more than two units apart. On any feasible ray, the projection of V exceeds that of U because the first disk limits the ray to within arcsin(1/40) of the positive horizontal axis. Thus every feasible pair must increase. Indeed, the two intervals cut by the ray are disjoint and their midpoints are the projected centers.

## How much change of alignment permits a tie?

Let α = atan2(9/5,41), a = 40 and b = ‖V‖. For a maximum change δ in physical orientation, rotate the second disk back toward the first by at most 4δ. A tie requires an intersection. For 0 ≤ 4δ ≤ α the smallest squared center distance is

    a² + b² − 2ab cos(α−4δ).

It first reaches 4 at

    δ* = [α − arccos((a²+b²−4)/(2ab))]/4.

This is approximately 0.02434447 degrees of physical rotation. At equality the midpoint witnesses a tie. Below it the disks stay disjoint for every permitted correction. The later center still projects farther along every ray meeting both disks, since its horizontal coordinate is at least b cos(2α) and the ray angle is at most arcsin(1/40) in magnitude. More explicitly, its horizontal coordinate exceeds 40.8 and its vertical coordinate has magnitude below 3.6. The ray slope has magnitude below 1/39, so the projection difference has the sign of a quantity greater than 0.8 − 3.6/39 > 0. Above it, choose a correction slightly larger than the critical one. The disks overlap in an open region, so two different radii on a ray through that region witness a reversal.

The angle is specific to these invented centers and error disks. We measured no camera or engine tracking tolerance. A reference with a vanishing fourth harmonic, unknown change of finish, unequal light transport or unbounded gain mismatch would require another analysis.

## Independent threshold check

Set s = tan(2δ). After rotating V clockwise through 4δ the horizontal coordinate becomes [41(1−s²) + (18/5)s]/(1+s²). Let D be the distance between disk centers. Then

    25(1+s²)(D²−4) = 6 − 7200s + 164006s².

This polynomial decreases from positive to negative over [0,1/1000]. Rational bisection and alternating series bounds for arctangent put the first contact between 0.02434446828° and 0.02434446829°. At s = 1/1000 a strict reversal is possible. Take the midpoint of the corrected centers, multiply it by 1.00001 for the first reading and by 0.99999 for the second. Both points are inside the appropriate disks.

Run `python acquisition/test_phase.py` to verify the bounds, projection order, witnesses and zero-reference rejection. Run `python acquisition/phase_figure.py` to reproduce the diagram and `python acquisition/test_phase_text.py` to check it against the example.

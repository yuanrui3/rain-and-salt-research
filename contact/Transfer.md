# Does saving two histories help when the shader is approximate?

The [analytic prediction](Continuation.md) averages the signed normal maps at the two extreme histories still possible after a probe reading. That average minimizes worst-case error on this path for the analytic shader. A fitted shader can shift the prediction away from the optimal centre. We test whether the extra history still helps against the original target.

## Locked comparison

Keep the [same synthetic reports](admissible.txt), exact feasible sets S with extrema a and b, all six continuations and the same 221 registered sites. The previous analytic scores and the [earlier fitted pair study](AppearanceResults.md) are known. This is a sensitivity analysis on a reused surface.

Use the [original network](../materials/calibration.npz) and the [24-knot table](../lookup/trial.py) fit once by its original training procedure. Both use the same [24,576 training examples](../materials/Design.md) on seeds 0–15. Seed 100 was outside those fits and has been inspected repeatedly since. Do not tune, change features, select sites or use any additional examples. Keep the model for a report fixed across its histories.

For each method compute the following two predictions. Both know the observation model, initial films and next event. Neither knows which history is real.

* **Two** averages the fitted signed normal maps for a and b.
* **One** uses the fitted map at the feasible history closest to (a+b)/2, breaking ties downwards. This is the same single-history control as before.

In each history apply the event before shading. Subtract unstamped from stamped at matching sites. Do not renormalize the differences or their average. Score each fixed prediction P against the analytic response F(t) over all t in S. Include sites where the true response is constant in t, since a fitted model can be biased there. Treat the stored binary64 prediction components as exact inputs to the bound. The proof concerns those outputs, without assuming derivative bounds for a network or a table.

## Bounding worst-case error away from the optimal centre

Use inner products divided by 221, summing all three components per site. Write A = F(a), B = F(b), M = (A+B)/2, v = P−M and L = b−a. Let H be the larger of the two endpoint errors. For any P,

    H² = ‖B−A‖²/4 + ‖v‖² + |⟨v,B−A⟩|.

This gives a lower bound on the worst squared error. It also separates error from hidden history, error from misplacing the centre, and alignment of the displacement with the chord.

Let k ≥ 0 bound ⟨F′(u),F′(w)⟩ from below throughout [a,b] wherever the derivatives exist. Enclose ⟨v,F′(u)⟩ in [l,h] there. Write X = t−a and Y = b−t. Integration gives

    ‖F(t)−P‖² − ‖A−P‖² ≤ −kXY − 2Xl,
    ‖F(t)−P‖² − ‖B−P‖² ≤ −kXY + 2Yh.

Indeed the common negative term bounds −⟨F(t)−A,B−F(t)⟩. If l ≥ 0 or h ≤ 0, one inequality already gives the endpoint maximum. Otherwise weight the two by Y/L and X/L. For L > 0 this bounds the excess over H² by XY(2(h−l)/L−k). Since XY ≤ L²/4, an upper bound on the worst squared error is

    H² + L max(0, 2(h−l)−kL)/4.

Use zero addition when either sign test succeeds, the set has only its endpoints, or L = 0. A zero addition certifies the maximum exactly at an endpoint. A positive addition may be loose. This argument requires only the analytic target to satisfy the derivative bounds.

## Decisions and checks

Use the existing [integer enclosures](enclose.py) and [16 derivative pieces](continue_surface.py). Take every piece with positive overlap and every pair of these pieces. Use the least pairwise lower bound for k and the minimum and maximum projection bounds for l and h. Stop on a negative k. Keep S and the original endpoints even if there are gaps. Do not subdivide further or try alternative certificates after seeing results. For each prediction report the lower and upper RMS bounds, whether the endpoint maximum was certified and the RMS displacement ‖v‖. Report the analytic optimum for comparison.

Declare a win for Two only if its upper error is smaller than One's lower error by more than 10⁻⁹ RMS. Reverse this for a loss. Declare a tie if the full interval for the difference is inside [−10⁻⁹,10⁻⁹]. Otherwise record unresolved. The primary question is whether Two wins for the network at all 13 Levels positions with error 1/256 mm and Dry. A single certified loss or tie refutes uniform improvement. An unresolved case prevents confirming it. Repeat for the table as a control. Report counts for each event and model across all 260 observations, including the 45 singletons. Include counts after collapsing identical feasible sets within each event and method. Give the largest RMS bound width and all primary results. These are constructed settings, without frequency weights.

Before accepting scores, compare the two fitted renderers to separate evaluations of their formulas at each required depth. Independently reconstruct both film branches, support masks and the scalar reference. Check the endpoint identity and compare errors against both endpoints and every feasible multiple of 1/32, with absolute tolerance 10⁻¹⁰ RMS. Check that a piecewise scan never exceeds a reported upper bound. Independently check the projected derivative intervals and all decision labels. Verify full removal, singleton equality, zero response outside the stamp, unit normals, and inclusion of constant sites in both errors. Test an affine path, an interior maximum on a curved path, reversal of predictions and corrupted bounds. Stop on disagreement.

Run `python -B contact/test_transfer_bound.py` to check the [bound implementation](transfer_bound.py) on [constructed examples](test_transfer_bound.py). The curved example F(t) = (2t,2t(1−t)) has nonnegative derivative inner products everywhere on [0,1]. For P = (1,−1), the distance at the middle is 1.5 and both endpoint distances are √2. This is why the analytic midpoint result alone cannot justify testing only the endpoints of an arbitrary fitted prediction.

These tests address one specific memory rule and a known event. They cannot establish that every single-history policy is worse, that two histories determine the optimum for a learned target, or that any difference is visible.

# Can moving the probe change the optimum when both diameters match?

The [slope test](SlopeResults.md) left nine comparisons open, all at zero reading error. In each, Moved allows more placements than the other design while the largest separation of indistinguishable histories stays the same. We know those outcomes. This check compares **which intervals** the two reports can hide.

## What suffices for equality

Call an ordered pair (a,b) with 0 ≤ a ≤ b ≤ 1 feasible if the two histories can give one common report. The [minimax argument](PositionRisk.md) gives worst-case error equal to half the largest endpoint RMS distance for the analytic signed roughness map. A longer interval that contains a shorter one cannot have smaller endpoint distance. This follows site by site from monotonicity, even when different sites change in opposite directions. It is unnecessary for a single report to allow every intermediate parameter between a and b.

If for **each** feasible pair (a,b) of design A there is **some** feasible pair (c,d) of B with c ≤ a and d ≥ b, the error under A cannot exceed the error under B. Mutual coverage proves equality. A gap in this coverage rule alone cannot prove strict inequality for a given material.

## Exact procedure

Use only the nine open cases in [the published table](slope.txt). At zero reading error the allowed scalar reports at each centre are finitely many affine functions. Require every slope to be nonzero. For every ordered pair of allowed functions solve

    u + v a = w + z b,     0 ≤ a ≤ b ≤ 1.

Intersect the line b = (u−w+v a)/z with the closed triangle. Retain points and segments, including the diagonal. Check that each design's largest b−a agrees exactly with its recorded diameter.

For a segment of A and a segment of B, write their endpoint pairs as affine functions of parameters r and s respectively, each in [0,1]. Clip the parameter square by c(s) ≤ a(r) and b(r) ≤ d(s). The projection of the resulting closed convex polygon onto r is empty, a point or a closed interval. Use its vertices, including degenerate intersections. Union these projections over the segments of B. The segment of A is covered exactly when the union fills [0,1]. Repeat in the other direction.

Recheck independently using the [event replay](check_position.py) for affine coefficients. Eliminate s algebraically and merge the resulting intervals. Check against a hand example where two segments together cover one but neither alone suffices. Include isolated points, reversed slopes, touching intervals and equal diameters with different maximal intervals.

## Decisions before evaluation

Verify Moved covers the other design in each case, as implied by allowing coincident shifts for Change or the same initial reading for Final. Stop on any failure of this control, diameter mismatch or disagreement between implementations. Report both directions at every centre. On each failed coverage provide a feasible pair outside the other's coverage, checked directly against every candidate segment. Keep the original two decision tables intact. Count only mutual coverage as an additional certified tie. Other cases remain unresolved. Do not infer a new ordering by sampling roughness values or retuning a threshold.

Run `python -B contact/test_endpoint_cover.py` for the [invented controls](test_endpoint_cover.py). Compare the [vertex construction](endpoint_cover.py) with the [independent elimination](cover_eliminate.py) on every generated segment pair.

These conclusions concern unrestricted response vectors and the single analytic path. They do not give the error for a predictor constrained to return a physical history.

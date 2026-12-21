# How often must two projected errors oppose each other?

## Question and scope

The [defrost replay](README.md) already reports mean lengths and mean squares. Replacing the analytic material with a fitted one increased mean normal error in all eight comparisons while reducing mean squared error in six. Does that rule out frequent partial cancellation in a directional measurement?

We derive a lower bound from those published summaries alone. This retrospective analysis reuses all eight normal rows of [the archive](results.txt). The two forecasts, two replay steps and two fitted materials share the same 512 training nights. Keep the 64 sites per night and equal weights. Do not refit or read per-site outcomes. Publish the calculation rule before tabulating the bounds. The signs and aggregates are already known.

## A random direction as a measuring device

At one site let S be the signed vector error in the weather-order difference of action responses under the analytic material. Let R be the additional error from the fitted material at the same forecast inputs. Total error is T = S + R. Draw a uniform unit vector u. Use the **same** u to project both errors. Write a = u·S, b = u·R and

    O = (|a| + |b| − |a+b|) / 2.

This is the smaller projected magnitude when the two signs oppose and zero otherwise. It extends the [scalar overlap calculation](../article/Action.md) with a change from subtraction to addition. Averaging over directions gives E|u·S| = ‖S‖/2 because the coordinate of a uniform sphere point is uniform on [−1,1]. Thus, with expectations also over sites and nights,

    m = E O = (E‖S‖ + E‖R‖ − E‖T‖)/4.

For nonzero E‖R‖, the fraction of mean absolute projected material error absorbed by this overlap is f = 2m/E‖R‖. Mean length improves precisely for f > 1/2. This fraction is a ratio of expectations. It is not the probability p = Pr(ab < 0). The event and O are invariant under u ↦ −u, so the same formulas hold on any fixed uniform hemisphere. No clamped lighting law is assumed.

## Two lower bounds from the same archive

Let M be the smaller of E‖S‖² and E‖R‖², assumed positive. Since O ≤ |b| on opposing projections and E b² = E‖R‖²/3, Cauchy–Schwarz gives p ≥ 3m²/M after also using a. Here E‖R‖² denotes the mean of the squared length.

For a sharper calculation condition on S and R. If either vector vanishes, define q = 0. Otherwise put q = θ/π for their mutual angle θ. The two signs disagree on a fraction q of the sphere by rotation in their span, so p = E q. Project T onto the unit direction of S to obtain ‖T‖ ≥ ‖S‖ + ‖R‖ cos θ. Consequently

    E[O given S,R] ≤ ‖R‖ sin²(πq/2) / 2.

Interchange S and R for the other bound. Applying Cauchy–Schwarz across sites and nights gives

    p ≥ 4m²/(C M),    C = max over 0 < q ≤ 1 of sin⁴(πq/2)/q.

To compute C set x = πq/2. The derivative has the sign of 4x − tan x. Its only interior zero is the positive solution of tan x = 4x, since tan x/x increases strictly from 1 to infinity. Keep the endpoint and zero limit in the check. This bound permits the projected error to increase even on an opposing pair if the added magnitude overshoots. It measures neither how many nights improved nor the angle between two individual surface normals.

## Locked reporting rule

For each of the eight rows, report m, f, the elementary lower bound and the angular lower bound. Use outward conservative limits for the inputs stored to 14 decimal places, allowing 10⁻¹⁴ absolute error in each mean for printing alone. This allowance covers rounding in the text file and makes no guarantee about upstream floating-point errors. Report m and f as enclosing intervals with endpoints rounded outward to eight decimal places. Evaluate the angular constant with an upper bound from a bracket for the root, verified by rational series bounds. Round probability lower bounds downward to 0.01 percentage point and label them as lower bounds. Compare the eight fractions with one half using interval arithmetic. If a range straddles a threshold, keep it unresolved. Do not infer the true prevalence or rank predictors by these lower bounds. Check the numerical recipe independently using constructed fields and integrate projected overlaps directly on those examples. No new weather group or rendered images enter the computation.

Run `python -B cancellation/test_projection.py` to check the [arithmetic](projection.py) on constructed inputs. The test integrates 18 examples, checks both sides of the half threshold and compares the exact bracket with a separate floating-point solve.

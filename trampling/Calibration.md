# When does a reference patch resolve the timing of five passes?

A camera may distinguish two scenes at every fixed setting yet fail to identify which scene produced a single reading. The [two sites](Patch.md) give an exact example. A second reading of a known, uniform reference can resolve it. The reference value matters.

## Same response, two different questions

Use the first normalized loss x at each site. Apply the same invented response f(x) = x − q x(1−x) locally, then average with the original 8 to 1 weights. Assume the endpoints are calibrated, registration is exact and the one unknown coefficient q lies in [1/2, 1]. A camera that applies f to the **pooled** loss would see identical values for both histories at every q.

Let m = 17/18 and let d be the weighted mean of x(1−x). The patch reading is y = m − d q. From the site values,

    batch     d_B = 1/36
    spaced    d_S = 1/36 + D,    D = 70/2883.

* **Matched pair.** With a common q, the batch is always brighter by Dq, at least D/2 in these invented units.
* **One unknown history.** The spaced reading at q = 1/2 equals the batch reading at q = 1/2 + D/(2d_B), which is below 1. Each explanation uses one consistent response. The unknown setting differs between explanations. The reading alone cannot always tell them apart.

This is a spatial response ambiguity. The [instrument memory example](../contact/Memory.md) concerns a different source of uncertainty over time.

## Exact error budget

Measure a uniform reference of known loss t with the same response. Its reading is z = t − kq, where k = t(1−t). Let the absolute errors on y and z be bounded by a and b, respectively. Allow every combination of errors within those bounds. For 0 < t < 1, **every reading pair identifies the history exactly when**

    2a + 2(d_B/k)b < D/2.

To see sufficiency, form y − (d_B/k)(z − t). Before error it equals m for the batch and m − Dq for spaced visits. The error can shift either result by at most a + (d_B/k)b. The midpoint m − D/4 separates them under the strict inequality.

To see necessity, set the spaced coefficient to 1/2 and increase the batch coefficient above 1/2 by

    h = max(0, D/2 − 2a) / d_B.

Since D < d_B this remains admissible. The two patch readings differ by at most 2a. If the strict inequality fails, the two reference readings differ by kh ≤ 2b. Their coordinatewise midpoints give exactly the same noisy observation under either explanation, including at equality. At t = 0 or 1, the original ambiguous pair also has identical reference readings for both histories.

## Which reference to use?

For equal error bounds e, the sharp threshold is e < Dk / [4(k + d_B)]. It is largest at t = 1/2, where k = 1/4. The threshold there is **21/3844 ≈ 0.00546** in normalized units. No collection of reference patches with the same worst-case error bound improves that guarantee in this model. Every known distribution of losses on [0,1] has mean x(1−x) at most 1/4, so the same pair of candidate coefficients that defeats the middle reference defeats all the others simultaneously. Repeated measurements could help under a statistical noise model.

The guarantee only covers the two specified histories with known weights, known endpoint calibration, a shared response between target and reference and bounded errors. No material, camera or neural model has been fitted to this law. A half-loss surface is an assumed available standard. A gray card of half reflectance would need separate justification.

## Check the calculation

Run `python -B trampling/test_calibration.py`. The [exact test](test_calibration.py) compares the inequality with feasibility of simultaneous readings using rational intersections in the two candidate coefficients. Its 351 comparisons use the site table directly. They cover t = 0, 1/8, …, 1, with separate error budgets at, below and above the boundary. The controls include noiseless endpoints, the pooled-input control, an explicit ambiguous pair and the equal-error optimum.

The [material test plan](ReadoutPlan.md) asks which conclusions survive when the two candidate responses are an analytic ice material and its learned approximation.

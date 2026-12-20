# What can a road sensor tell us about a neighbouring patch?

**Two individually valid error bounds can leave the wrong method in contention.** In the example below, intersecting the bounds gives a possible water-film average of 0–50 µm. Requiring a single field to satisfy all the observations and rate limits narrows the range to 0–40 µm. That is enough to distinguish two predictions. The numbers are invented.

## One observation, two overlapping averages

Three samples A, B and C lie on the same surface during a single run. A and B can represent two sites at one time, and C a later reading at B. Alternatively, C can precede B. The calculation needs the limits on changes, not their direction.

Let the film heights be a, b and c in micrometres, each between 0 and 160. Suppose a sensor gives the exact average (a + b)/2 = 10. We want the average T = (b + c)/2. Suppose independent information guarantees |b − a| ≤ 40 and |c − b| ≤ 40.

| Information used | Range for T | Reason |
|---|---:|---|
| Average and physical range | 0–90 | At most 20 at B and at most 160 at C |
| Rate bound on the difference of averages | 0–50 | T − 10 = (c − a)/2, with absolute value at most 40. Apply nonnegativity. |
| Both bounds intersected | 0–50 | The first interval contains the second |
| One field satisfying everything | 0–40 | b ≤ 20 forces c ≤ b + 40 ≤ 60 |

The rate-only discrepancy of 40 is attainable without fixing the sensor average, for example at (0,40,80). That field does not match this reading. The second row is an outer bound after inserting the observed average.

With all constraints present, (20,0,0) attains the lower endpoint and (0,20,60) attains the upper one. Every intermediate T is feasible by interpolation. A prediction of 35 µm beats 55 µm on squared error throughout the joint interval. The difference in loss is 40T − 1,800 µm² when T is expressed numerically in µm. The intersected interval extends past the tie at 45 and cannot certify this preference. These forecasts and thresholds are illustrative. They do not come from a road dataset.

![Film pairs and the prediction tie](footprint.svg)

The green polygon shows all possible heights at B and C. The dashed line marks their average of 45 µm. Run `python observability/footprint_figure.py` to reproduce the [figure](footprint_figure.py).

## Geometry and an exact check

This extends the [one-average calculation](Band.md) to a finite set of registered space-time samples with limits on changes. The [point-reading argument](RoadFilm.md) cannot be applied by treating an average as the value at its centre.

A sample is one unknown xᵢ. Use the same unknown wherever the same site and acquisition time enter two averages. A nonnegative normalized row of weights p with an observed band [l,u] contributes two inequalities. An edge with a calibrated change limit dᵢⱼ contributes two more.

    p · x ≤ u                 −p · x ≤ −l
    xⱼ − xᵢ ≤ dᵢⱼ            xᵢ − xⱼ ≤ dᵢⱼ

Include both physical bounds at every node. Use an objective c for the target average or the signed difference of two averages on this same field. Do not join separate weather histories through a node just because they share coordinates.

The edge inequalities have a transport interpretation. Moving weight w across one edge changes a weighted sum by at most w dᵢⱼ. Summing those costs along a transport plan gives an upper bound on the difference of two readings. The example moves half a unit from A through B to C. The additional physical and measurement inequalities can improve that bound.

Write all rows as Mx ≤ b. A feasible field x and nonnegative row weights y with Mᵀy = c and bᵀy = cᵀx certify the exact maximum. For every feasible field z, cᵀz = yᵀMz ≤ yᵀb. Apply the same reasoning to −c for the minimum. In the example, add the inequalities a + b ≤ 20, −a ≤ 0 and (c − b)/2 ≤ 20. Their sum is T ≤ 40.

The [small rational solver](footprint_lp.py) uses standard [linear programming duality](https://web.stanford.edu/~boyd/cvxbook/), chapter 5. A nonempty bounded polytope has a maximizing vertex. The objective is a nonnegative combination of active normals there. One can drop linearly dependent terms until the remaining positive terms are independent, then complete them to a basis of active rows with zero weights. Enumerating those bases finds both the field and its certificate. A separate check verifies the two certificates without solving a linear system. The enumeration is combinatorial and intended for tiny verification cases only.

## A check that caught a mistake

Our first independent check enumerated only integer heights. It missed a possible value even though every measurement and rate limit was integral. Consider four nonnegative values at most 4, with

    x₀ + x₃ = 2,           1 ≤ x₁ ≤ 2,
    |x₀ − x₁| ≤ 1,         |x₁ − x₃| ≤ 2,
    |x₂ − x₃| ≤ 1,         |x₀ − x₂| ≤ 2.

Integer fields gave a minimum of −1 for x₁ − x₂. In fact, adding x₂ ≤ x₀ + 2 and x₂ ≤ x₃ + 1 yields 2x₂ ≤ 5. The minimum is −1.5, attained at (0.5,1,2.5,1.5). The revised test keeps the integer result and checks this fractional witness. Finer sampling alone would not prove optimality.

Run `python observability/test_footprint_lp.py` for [the checks](test_footprint_lp.py). The three-node check uses the closed form below for 90 configurations. The four-node calculation compares four objectives against half-step enumeration, including an identically zero objective. Five altered certificates for the road example are rejected.

A further check caught a rounding problem in the separate proof verifier. When maximizing x on [0,1], a witness of 1 − 2⁻⁵⁴ falls short. Passing the objective coefficient as a floating-point 1.0 rounded the product to 1 and the first verifier accepted that witness. The verifier now accepts only integers or explicit rational values, just like the solver. Both the false proof and the floating-point input are rejected.

For the three-node pattern replace 160 by H, the exact reading by [l,u] and the two edge limits by d and e. Then

    b_min = max(0, 2l − H, l − d/2)
    b_max = min(H, 2u, u + d/2).

The lower limit follows by maximizing a at fixed b and the upper limit by minimizing it. Setting a = 2l − b_min or a = 2u − b_max realizes each endpoint. Choose c = max(0,b_min − e) or c = min(H,b_max + e), respectively.

These certificates apply to the stated discrete linear readings. An exposure over a continuous area needs calibrated integration weights and control of any discretization error. A water-film bound does not by itself bound a nonlinear highlight or supply reference normals. Keep the [direct registration test](Sampling.md) separate.

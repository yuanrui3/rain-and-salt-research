# Must a surface prediction come from one possible history?

An unrestricted signed roughness map can minimize error by averaging two endpoint maps. A game typically stores a physical state and asks a shader for its response. That constraint can change the optimal prediction. Here we separate two requirements. The predicted state might only have to lie on the original drying path, or it might also have to explain the observation.

The [probe measurements](PositionResults.md) and [unrestricted ordering](RiskResults.md) are known. Reuse the same 221 sites, the same drying path and the same bounded measurement errors. Restrict to the original analytic signed roughness F(t), with the all-site RMS norm. The parameter t describes the allocation of loss. It is not elapsed time.

## Three prediction sets

For an observed report y let S be all histories consistent with y, including all permitted shifts and all errors within bounds. It is a finite union of closed intervals in [0,1]. Include isolated points. Write a = min S and b = max S.

* **Map.** Predict any vector. As [proved previously](PositionRisk.md), the optimal worst-case error is R = ‖F(b) − F(a)‖/2.
* **Path.** Predict F(t) for any t in [0,1].
* **Consistent.** Predict F(t) with t in S.

For either constrained prediction, the maximum error over S is attained at an endpoint. Every coordinate changes monotonically in its own direction. For histories on the left of t the distance to F(t) is greatest at a, and on the right it is greatest at b. Moving a prediction outside [a,b] to the nearest endpoint cannot increase error. If a = b all three errors vanish.

For a < b, on [a,b] the distance to F(a) increases strictly and continuously while the distance to F(b) decreases strictly and continuously. Thus the path optimum is the unique point where the distances agree. Equivalently it is where the projection of F(t) onto the chord crosses the chord midpoint. If that point is feasible, the consistent optimum has the same error. Otherwise compare only the nearest feasible parameters on either side of it. Greater distance in parameter need not mean greater distance in the output when comparing opposite sides.

## Bounds independent of which report was observed

If the derivative magnitude of each changing coordinate varies by a factor strictly below 3/2 as in the [slope calculation](RiskSlope.md), each half of [a,b] contributes strictly less than 3/5 of that coordinate's total absolute change. Indeed, the two halves have equal lengths and the larger integral is strictly below 3/2 times the smaller. Constant coordinates contribute zero. Choosing the parameter midpoint gives path error strictly below 6R/5 for R positive. This is an upper bound on the optimum. For a connected S it bounds the consistent error too.

Choosing a feasible endpoint always gives error 2R. For S consisting only of the two endpoints this is the best consistent error. The factor of two is attained even for a linear scalar response. For example an unknown choice between reports t and t + 1 with zero noise yields S = {0,1} at reading 1. Restricting t to [0,1] alone has no cost in this example. Requiring it to explain the observation doubles the error.

## Retrospective comparison fixed before evaluating the witnesses

Use the single shared report already stored in each of the 260 [diameter witnesses](position.txt), retaining every tie choice as recorded. These witnesses maximize parameter separation. They need not maximize the cost of constraining a prediction. Do not generalize their counts to arbitrary reports or independent recordings.

1. Build S by intersecting the exact affine component bands with [0,1] for each shift choice, then merge overlapping or touching intervals. Recover a and b directly from all feasible histories. Require agreement with the sorted pair in the archive. Independently reconstruct each report model from patch endpoint averages. Test constant rows, isolated points, equality at a bound and disconnected alternatives on invented cases.
2. For each positive diameter solve the path problem by bisection on the squared endpoint distance difference until the parameter bracket is shorter than 10⁻¹². For the consistent prediction also solve within every feasible interval independently and compare maximum errors with the two-neighbour solution. Check the path root independently using the chord projection. Verify map error and each constrained error using both original implementations of the analytic material, requiring absolute agreement within 10⁻¹⁰ RMS. Reject ratios outside the proved bounds by more than this tolerance in absolute error. Stop on disagreement.
3. The primary comparison uses Levels at e = 1 and all 13 nominal centres. Report connected and disconnected counts, and the number for which requiring consistency raises error over the path by more than 10⁻⁹ RMS. Also report the increase from Map to Path at the same threshold. Report smaller differences as below resolution. Repeat for all modes and settings, keeping zero diameters separate. Report the largest positive-diameter error ratios relative to R and all cases where S is exactly two isolated points. Withhold ratios for R ≤ 10⁻¹⁰ and give their count.

Use the archived rational report values without reselecting any tie. Use one exact reading identity per row. Require the path estimate of t from the two solvers to agree within 10⁻⁸, and require both solvers to give the same decision at every reporting threshold. The finite interval endpoints must coincide between [band intersection](admissible.py) and [partition by all breakpoints](admissible_check.py). Run `python -B contact/test_admissible.py` for [invented controls](test_admissible.py). A zero diameter is a connected singleton, included in the connected count but excluded from the positive-diameter comparisons. Report the number of withheld ratios among the positive diameters separately. When reporting numerical increases, keep all cases at or below the threshold together, including exact equality. Record worst ratios with the corresponding mode, position and error bound. Report the original midpoint and the two constrained errors, plus the feasible intervals, for every row.

This is an information constraint on predictions for one known material. It does not establish that a physical predictor can learn the optimum, that the engine stores an inadmissible map or that the change is visible.

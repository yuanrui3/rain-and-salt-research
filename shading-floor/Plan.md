# Does a shared heat grid impose a lower bound on the peak shading error?

Freeze before computing any shading distances for the optimized table or minimizing over candidate materials. Retrospective question prompted by the identical rounded peak values in the [fixed table study](../finite-save/Results.md). The [grid design](../grid-cover/Results.md) already fixed the 32-bit radius-two construction and tested counts. Its shading peaks were not used to choose the table.

## Fixed inputs and scope

Reuse the three synthetic forecasts, complete real-valued initial heat domain [0,1], liquid phase with zero rime, continuous cooling law, 721 observation times and the two frozen registered evaluators at 16 sites. Save once and reload once. The encoder sees initial heat and may use only upper endpoints q/(2^32−1) with exact comparison. The decoder chooses a heat in [0,1] from the record and repeats the weather event. For the lower bound relax the decoder further by allowing a different attainable material symbol for each forecast and timestamp. The output at one timestamp must be one whole registered field. The upper bound uses the actual common heat stored in the fixed optimized 32-bit table. Preserve its 30,723 records exactly.

For normals use the largest Euclidean chord between corresponding unit normals over sites. For roughness use the largest absolute difference over corresponding sites. Analyze the two channels separately. Take a maximum across all heats, times and forecasts. No perceptual threshold, empirical weighting, retraining, altered weather, or game performance conclusion.

## Lower bounds

At a canonical transition x and a changing observation, let A and B denote the two adjacent fields at that observation. Require every canonical transition to lie strictly inside a grid cell by exact enclosure. The same record must serve both sides. By the triangle inequality, any deterministic field including unrestricted outputs incurs at least d(A,B)/2 on one side.

For a stronger bound, collect the set S of all symbols reachable at that observation under that forecast over the entire heat interval. Compute min over C in S of max(d(A,C),d(B,C)). Every admissible common heat maps to a symbol in S. Relaxing consistency across time and forecasts can only lower the minimum. Do not assume C must be A or B. Maximize this quantity over transitions and changed observations. Any code count, including one code per grid cell, is subject to both bounds. Neither bound is asserted for encoders with input side information or endpoints outside this grid.

## Upper bound

Rebuild the published 32-bit greedy table on the certified joint path. Recover it through the byte reader and check 245,780 bytes. Evaluate every nonempty segment in each branch using the [finite storage sweep](../finite-save/Plan.md), including zero. Require worst timestamp error two. Evaluate every differing pair of symbols and count equal symbols as zero after checking the gate. Maximize the actual field distances separately, retaining a first witness by increasing forecast magnitude, segment, time and site. Do not infer that this construction minimizes shading unless its upper bound agrees numerically with the lower bound.

## Checks and decision

Use both registered evaluators and verify unit length, finiteness, gate equivalence and component agreement within 10⁻¹². Build a pairwise distance matrix per channel for reached symbols. Check the lower bound by a second computation that directly enumerates candidates for each unique combination of observation support and adjacent symbols. Verify each transition's two symbols are in the candidate set. Cross-check candidate sets from independent forward and reverse traversals of the raw traces. Check the actual peak by a second direct traversal of changed pairs. Require both methods and both evaluators to agree on each magnitude within 10⁻¹². Preserve mismatches and stop on failed checks. The first evaluator supplies witnesses. Break ties for lower bounds by increasing forecast magnitude, transition index, observation index and canonical byte pair. Use the smallest minimizing pair as the center.

Report per-forecast and overall half-distance, reachable lower bound, optimized upper bound and remaining gap for each channel. Report the maximizing reachable lower witness with branch, time, transition, two symbols, chosen center and candidate count. Report values to twelve decimal places. A gap with absolute value at most 10⁻¹² is numerical agreement on this fixture. A larger positive gap is unresolved. A negative gap below −10⁻¹² is a failed check. An unrestricted-output lower bound need not be attainable. No assessment of expected or human-visible errors.

## Numerical conventions

Use the same canonical target as the finite table study. Within a branch represent each canonical symbol by its lexicographically first reached raw pair. All raw pairs in that group must match its registered field within the component tolerance. Bounds concern that canonical numerical target. For the global row take extrema of branch results independently. Use zero-based transition indices within each forecast, in order of increasing heat. A segment is the singleton heat zero followed by the successive right-closed intervals formed by merging table and branch cuts. Report time in seconds. Other indices are zero-based. Display absolute gaps within tolerance as zero. Test decisions before display rounding. Report both maximizing witnesses if the half-distance and reachable maxima differ in location.

Before scoring, run `python shading-floor/test_bounds.py`, `python shading-floor/test_floor.py`, `python shading-floor/test_extrema.py` and `python shading-floor/test_audit_floor.py` on invented fields, including a third center strictly better than both endpoints, a missing intermediate symbol, and component maxima at different sites.

# A conflict can span the entire trajectory

For any length T ≥ 3 we can construct two integer signals that admit a common reading on every proper contiguous subwindow but none on the full interval. This extends the [three-reading example](GapUnequal.md). Error magnitude is at most one. Limits on the change of error differ between candidates only on the first and last steps.

1. Begin with code pair (0,2). The reading must be one.
2. Alternate (1,0) and (0,1) for the T−2 interior readings, starting at (1,0). Each reading can only be zero or one.
3. After (1,0) end at (0,2). After (0,1) end at (2,0). Either ending requires a reading of one.

On the first edge, limits (1,2) require the first interior reading to be one. Between interior readings use limits (1,1). Whenever the two signals change by +1 and −1 respectively, a common reading must have a nonnegative change and a nonpositive change at once. The same holds with the signals reversed. Thus all interior readings must agree.

On the last edge give the candidate rising from zero to two a limit of one and the other a limit of two. The common reading must rise at least one unit to end at one. This forces the last interior reading to be zero, contradicting the first edge.

The longest proper prefix admits all ones. The longest proper suffix admits all zeros followed by one. Every proper contiguous subwindow inherits a witness from one of these. Swapping the final limits permits all ones throughout. Relaxing all limits to two allows every sequence of interior zeros and ones, yielding exactly 2^(T−2) transcripts.

A fixed-length window tested in isolation can therefore miss a conflict. A streaming check needs only the current feasible interval and previous codes. Resetting that interval at a chunk boundary can discard a constraint that matters arbitrarily far ahead. An [endpoint relation](GapChunk.md) lets independently processed segments retain this information.

We checked lengths 3–128 by propagation and direct reading-state counts, with exhaustive enumeration through length eight. These are arbitrary candidate signals. We have not shown that this sequence of limits arises from any measured motion. See the [plan](GapWindowPlan.md), [two computations](gap_window.py) and [counts](gap-window.txt).

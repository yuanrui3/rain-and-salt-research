# The bits needed for a final difference depend on what happens next

Suppose an action and its omission leave a site at states x and y. Both branches then receive the same prescribed sequence of signed integer changes, clipped at zero and N after each step. How much of the sequence must survive a time skip if only the signed difference matters?

## Query at the end of the window

The [full update](RecoveryWindow.md) has the form f(x) = l + min(w, max(0, x − s)). For f(x) − f(y), the offset l cancels. For x ≥ y the answer is the length of the intersection of [y,x] with [s,s+w]. For x < y reverse the sign.

All constants produce zero. Every positive-width interval with integer endpoints occurs. Two different intervals disagree on some adjacent input pair because the answer on (j+1,j) is one exactly for s ≤ j < s+w. Thus a deterministic summary for all possible starting pairs needs exactly 1 + N(N+1)/2 labels. At N = 255 this is 32,641 labels or 15 fixed-width bits. The [encoder](contrast_window.py) reserves zero for constants and orders intervals by upper endpoint, then lower endpoint.

## Query after an unknown continuation

For cap 3, the changes (+1,−1) and (+1) both give contrast two on (2,0). They even agree on every starting contrast query. Append one more +1 to both histories. The answers become two and one because only one history now clips at the top.

For the general lower bound, the empty continuation already separates distinct intervals. Take two maps with the same positive width w and start s but offsets l₁ < l₂. Append an upward change N − l₂ − w + 1. On the pair (s+w,s) the first map retains contrast w, while the second falls to w − 1. This separates every nonconstant map. All constants remain equivalent because the two states agree before the continuation and both receive identical updates. Keeping the full map except for collapsing constants therefore reaches the exact count

    1 + N(N + 1)(2N + 1)/6.

At N = 255 this requires 23 fixed-width bits. A 15-bit record suffices for a terminal contrast query but can lose information needed to resume a simulation. Both counts assume arbitrary initial pairs and prescribed shared updates. Neither applies to a solver that recomputes different loads for the two branches.

Run `python contact/test_contrast_window.py` to check all initial pairs against explicit reachable tables at caps 0 through 8, all interval labels at cap 255, and the separation by upward continuations on the small caps.

The [material observation calculation](ShadedWindow.md) replaces the final integer state with a fixed table of roughness values. The number of distinguishable differences can change even if the underlying updates stay the same.

If both starting states are known before encoding, a [single action pair](KnownPair.md) admits a smaller exact record. For example, with initial gap one and cap 255, eight bits suffice even for arbitrary shared continuations.

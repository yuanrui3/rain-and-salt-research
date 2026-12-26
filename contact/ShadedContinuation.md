# A single visible step can restore the full continuation requirement

Suppose the same fixed material table F is used at the end of any future shared update sequence. The [terminal count](ShadedWindow.md) can be small when F has plateaus. Does that still help if the observation time can change?

For a nonconstant table choose one edge r with F(r+1) ≠ F(r). For each threshold j from 0 to N−1, the [reachable maps](RecoveryWindow.md) include the width-one update with start j and low value r. This continuation sends all inputs at most j to r and the rest to r+1. It therefore converts a crossing of j into a nonzero output difference.

Consider a history map f. Test adjacent starting states (i+1,i) after the threshold continuation at j. The difference is nonzero exactly when f(i) = j and f(i+1) = j+1, since every increment of f is either zero or one. Collecting the nonzero answers gives all rising input edges and their absolute output positions. For a nonconstant map the first such edge identifies the start and low value, and the number of edges gives the width. Thus every nonconstant map has a distinct signature. Constants all give zero on every paired query after every shared continuation.

The exact number of classes is consequently the [continued state count](ContrastWindow.md), 1 + Σ k² for k from 1 to N, even for a binary observation with only one transition. A constant table instead needs one class. With N = 255 the two cases require 23 and zero fixed-width bits. This assumes arbitrary continuations of unbounded length, unknown starting pairs, identical updates and exact output differences. A bounded forecast horizon or an observation tolerance would change the available tests.

Run `python contact/test_shaded_continuation.py` for invented binary observations. The test enumerates all reachable maps from unit steps, then compares the signatures above with a direct search using every reachable continuation on small chains.

For a bounded number of additional unit changes, the [finite horizon calculation](Horizon.md) distinguishes the first step requiring 23 bits from the first step that separates every nonconstant map.

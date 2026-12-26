# A single known action pair needs less history

The [window problem](ContrastWindow.md) requires one record to answer any starting pair. A replay following one action and its omission can instead know both inputs before it encodes the updates. Suppose their order and initial separation d are known to the decoder. Both receive the same signed integer changes clipped to [0,N]. Only the difference is requested. We use the upper state minus the lower and restore the sign from the known order.

## Exact count

A shared change preserves order and cannot increase the gap. Every ordered endpoint pair (a,a+w) with 0 ≤ w ≤ d and 0 ≤ a ≤ N − w is attainable. If the lower starting value is x, subtract x to obtain (0,d), subtract d − w to obtain (0,w), then add a. Each change can be split into unit steps.

For the immediate state difference, the d + 1 possible gaps suffice and are necessary. For a difference after any further shared sequence, all equal pairs can share a label because they stay equal. All unequal pairs are distinguishable. For state observations, a gap difference is already visible. Two equal positive gaps at different heights reach the cap at different times under repeated positive changes.

More generally, let the output be any fixed nonconstant table F. Choose one edge r with F(r+1) ≠ F(r). The [threshold continuations](ShadedContinuation.md) send values at most j to r and larger values to r+1. The nonzero responses across thresholds j identify exactly the integers from a through a+w−1. This recovers both endpoints for any positive gap. The label count for arbitrary continuation is therefore

    1 + Σ from w = 1 to d of (N − w + 1) = 1 + d(2N + 1 − d)/2.

When F is constant, one label suffices. The immediate state count above is specific to the identity table.

| Cap 255, known initial gap | Immediate state difference | Difference after any shared continuation, nonconstant table |
|---|---:|---:|
| 0 | 0 bits | 0 bits |
| 1 | 1 bit | 8 bits |
| 255 | 8 bits | 15 bits |

These are exact fixed-width requirements for a single pair. They exclude the known order, initial gap and decoder. The [implementation](known_pair.py) assigns zero to equality and lists other pairs by gap and then lower endpoint. After equality it uses (0,0) as a representative, so it cannot recover the original common state. A later action applied to just one branch would break that equivalence. For example, (0,0) and (N,N) respond differently to adding one to the second branch when N is positive.

Run `python contact/test_known_pair.py`. It explores both unit changes from each of 120 starting pairs through cap seven. Through cap five it checks every binary table against all reachable continuations. It also checks label round trips for the widest starting pair at cap 255. The calculations use invented dynamics and make no claim about physical recovery or measured storage in the game.

The [one-sided action calculation](BranchAction.md) gives the exact cost of keeping equal pairs distinct when a future action can affect just one branch.

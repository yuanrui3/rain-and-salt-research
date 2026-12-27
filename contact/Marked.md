# Two extra bits for an action inside a time skip

Suppose a weather history raises and lowers an integer depth by unit steps, clipping after each step. Somewhere in that history a player may add one extra unit. We want both final depths, with and without the action, for **any starting depth**. We know the cap but do not supply the history or the action time to the reader.

At cap 255 a single baseline map requires 23 bits. The pair requires **25 bits**. Treating the two maps as unrelated would take 45 bits with joint packing or 46 bits in two fixed fields. We count exact endpoints of an invented scalar process. There is no clock, surface shading, intermediate query or physical calibration in this result.

## Why the baseline cannot answer both questions

Subtract the cap in unit steps. This resets every input to zero. Adding one at the end gives one. Adding it before the reset gives zero. Both histories have the same baseline. The [final action query](BranchAction.md) keeps the action after a shared continuation. Here the boundary is internal and the later steps may erase the action.

## Which responses are possible?

Let N be the cap. Every sequence of shifts gives a constant or a ramp

    F(x) = c + min(w, max(0, x − a)).

Clipping an upward or downward shift changes the floor or removes an end of the rising interval. Conversely, subtract a units, add N−w, subtract N−w, then add c. This constructs any such ramp with 0 ≤ a,c ≤ N−w. A constant has only its height as a parameter.

Write P and S for the maps before and after the action. The baseline is S(P(x)). Adding one changes the result precisely when P(x) is the lower endpoint of a rising edge of S. These endpoints form a contiguous interval. Thus the effect is either zero or one, and the inputs with effect one form an interval.

**Nonconstant baseline.** Every edge where F rises forces both P and S to rise. The action must work at inputs a through a+w−1. On the left plateau it either works everywhere or nowhere. If P rises into input a, then P(x)<P(a) for every earlier x. Any earlier active edge of S would then make F rise before a. If P does not rise into a, it must be flat from the beginning through a, because its rising edges are consecutive and it rises just after a. Similarly, if the action works at a+w, P must be flat thereafter. Otherwise it cannot work at any later input.

To exclude a nonempty left plateau, P must rise at least once before the core, so P(a) ≥ 1. Write L=1 for this exclusion and L=0 otherwise. Write R=1 when the action also works on the right plateau starting at a+w. This requires c+w<N. The marked state must have room for L+w+R levels above zero. These restrictions suffice. Choose

    P(x) = min(w+L, max(0, x−a+L))
    S(y) = c + min(w+R, max(0, y−L)).

For fixed w put d=N−w. Across all a there are 2d+1 choices of a and L. Across all c there are 2d+1 choices of c and R. The room restriction rules out exactly one combination when d=1, namely a=1, c=0 and L=R=1. At d=0 neither flag is available.

**Constant baseline.** The effect can be empty or a suffix. If the action works at any input, P can never rise afterward without raising F. An empty effect uses a constant S. For c<N a full effect uses P=0 and a single rising edge of S at zero. A suffix beginning at t>0 uses a step from zero to one at t in P and a rise from one to two in the input to S, with output floor c. This requires N≥2. At N=1 the sole prohibited suffix is t=1 at c=0.

## Count and checks

For N≥2 the constants contribute (N+1)². Summing odd squares over d=0 through N−1 and removing the single exception gives N(4N²−1)/3 − 1 nonconstant pairs. Caps zero and one have one and four pairs respectively. Distinct pairs differ on some input and branch, so an exact record must distinguish all of them.

At cap 255 there are 22,173,950 pairs. A [dense index](MarkedCodec.md) attains the bit count. The [independent check](test_marked.py) exhausts both branches at caps zero through twelve and verifies every construction. Reflecting depth about the midpoint exchanges additions and subtractions while **preserving chronological order**. The [plan](MarkedPlan.md) called this a time reversal in error. Actual reversal of the sequence is a different operation. A [two-direction query](MarkedBoth.md) allows a choice of addition or subtraction at the same boundary.

[Calculation](marked.py) · [Counts](marked.txt). Columns give cap, baseline count, paired count, independent product, then bits for baseline, paired, independent product and separate fields.

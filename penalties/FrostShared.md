# Equal sums across the two arms settled the last 24 comparisons

All 24 storm pairs left unresolved by [within-arm cancellation](FrostCancel.md) shared the same nonempty signed input counts across the two training weights. This forced a tie in each rounded channel. Every one of the 24 had a strict continuous ranking in at least one channel, so **all 24 changed**. Five had been missed by a first-order prediction.

## Cancel before measuring the length

For each coverage and frost code pair, count its appearances with positive sign and subtract its appearances with negative sign. Drop entries whose net count is zero. The resulting map specifies a linear combination of material outputs at a fixed site. Equal maps give equal signed fields. Negating all counts reverses the field and preserves its RMS length. Neither argument assumes a linear shader.

For example, suppose the two arms produce signed combinations

    F(x) + F(y) − F(x) − F(z)
    F(w) + F(y) − F(z) − F(w).

Both reduce to F(y) − F(z). Their drift magnitudes must agree even if the individual magnitudes are unknown. The rule sets the gap between those magnitudes to zero. A nonempty map alone does not prove positive drift.

## A comparison of the three tests

At eight bits the [original intervals](FrostSigned.md) settled 93 of 164 cases. Checking zero counts within arms raised this to 140. Checking equal or opposite counts between arms raised it to 164. At sixteen bits the intervals already settled all 164 cases. On [intermediate grids](FrostTransfer.md) twenty distinct storms had at least one unresolved comparison, and one numerical interval missed its measured gap.

Both empty means that each arm cancels separately. Equal and opposite count only nonempty maps. The subset is fixed at the 24 pairs unresolved after the eight-bit zero test. The last column counts incorrect eight-bit point decisions that the combined rule settled correctly.

| Bits | Group | Both empty | Equal | Opposite | Neither | Agreement | Change | Unresolved | Point errors resolved |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 | All | 112 | 24 | 0 | 28 | 80 | 84 | 0 | 24 |
| 8 | Subset | 0 | 24 | 0 | 0 | 0 | 24 | 0 | 5 |
| 16 | All | 55 | 5 | 0 | 104 | 155 | 9 | 0 | — |
| 16 | Subset | 0 | 0 | 0 | 24 | 23 | 1 | 0 | — |

We saw no lost or reversed decisions, incorrect predictions, excluded labels or numerical gap violations. Every forced equality also gave a zero floating-point gap. Opposite maps worked in constructed controls but contributed no observed case.

The [design](FrostSharedPlan.md) followed the zero test. The [implementation](frost_shared.py) matched input permutations independently and verified the signed relations using exact ratios of measured values. Run `python -B penalties/test_frost_shared.py`. These retrospective results concern the same 164 previously inspected synthetic pairs with fixed reference coverage. They provide no speed estimate or expectation of complete resolution on other data. The exact identities require the same deterministic function at corresponding sites. The other decisions use ordinary floating-point intervals without directed rounding.

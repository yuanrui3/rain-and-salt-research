# A late pair can move without changing any of five scores

Two synthetic sites have identical early pairs and different late pairs. Exchanging the late pairs leaves a complete set of unique keys. It also permutes the two vectors of local scores. Every symmetric summary of those vectors survives, even the full joint histogram. The values at both named sites change.

The [fixture](ObliquePlan.md) uses a tilted midpoint. Carrying the early chord by rotation about the y axis gives (3/5, 0, −4/5). Its dot product with the late chord is s/2, compared with 3s/10 before transport. The two openings are π/3, so arc transport multiplies each chord by π/3.

The [test](test_oblique.py) checks these sums of squared distances **before** division by 2,624 and taking square roots. E uses the fixed frame, C transports the chord and A transports the arc. L and U bound the arc distance.

| Assignment | E² | C² | A² | L² | U² | Sites changed |
|---|---:|---:|---:|---:|---:|---:|
| Original | 4 | 4 | 4π²/9 | 3.2 | 6.4 | 0 |
| Exchange late pairs | 4 | 4 | 4π²/9 | 3.2 | 6.4 | 2 |
| Move each late pair to an empty neighbor | 4 | 4 | 4π²/9 | 4 | 16/3 | 4 |

In the last row each affected site has just one open pair, so its chord contributes one squared unit in either frame. The two bounds detect this change. They miss the first exchange. Excluding row 30 detects that exchange because the remaining sum of C² falls from 3 to 1. Exchanges within the retained rows could still escape that check.

Both transport implementations passed. Reversing keyed record order preserved the field, while missing and duplicate records failed assembly. A capture needs an independent link between site and payload before any reordering. These constructed examples establish no rate of such errors in measured data.

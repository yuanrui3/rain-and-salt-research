# Pairwise ambiguity need not give one common observation

Take inputs 0 and 2 and three possible integer responses. The first always returns zero, the second always returns two, and the third returns its input. All are reachable by clipping or leaving the input alone. Allow each world an additive error of magnitude at most one, changing by at most one between readings. Every pair can produce a common transcript. **No transcript works for all three.**

The two constants force (1, 1). Under the identity response, that transcript would need errors (+1, −1), a jump of two. Witnesses for the other pairs are (0, 1) for zero and identity and (1, 2) for two and identity. The [pairwise rule](GapPath.md) therefore answers a different question from joint feasibility. Any shared pair still suffices for a two-world prediction bound.

This example is minimal in three respects. Two worlds already constitute one pair. For one reading, pairwise intersecting integer intervals have a common integer. With cap one and zero error all compatible signals coincide. With cap one and positive integer error, a constant zero transcript works if changes of one are allowed. If changes are forbidden, all compatible signals differ by constants and the first signal itself works.

## Exact joint check

At time t, intersect the code range with all intervals of radius R about the candidate codes. For each transition, intersect all intervals of radius D about the candidates' code increments. An empty intersection rejects the family. Otherwise add the allowed increment interval to the previous feasible reading interval, then intersect with the current reading interval. All endpoints are integers. Every intermediate integer in a sum of two integer intervals is attainable, so this propagation is exact. Starting at the last interval, choose a predecessor in the previous interval consistent with the step bounds to reconstruct a witness.

A failed propagation can also be checked locally. For example, a lower bound on the reading at an earlier time plus the sum of subsequent minimum increments may exceed a later upper bound. The reverse inequality checks excessive downward movement. A [tight certificate bound](GapCertificate.md) limits how many signals are needed to explain a conflict.

| Cap | Probe count | Triples tested | Pairwise compatible | Jointly compatible |
|---|---:|---:|---:|---:|
| 2 | 2 | 84 | 55 | 53 |
| 2 | 3 | 2,925 | 1,508 | 1,456 |
| 3, reachable response tables | 4 | 816 | 586 | 586 |

All rows use R = D = 1. The first two include arbitrary strings. The third uses every reachable table with consecutive ascending probes. The discrepancy disappeared there. Explicit transcript intersections confirmed every decision, including the other tested parameter settings. See the [plan](GapFamilyPlan.md), [algorithm and rejection checks](gap_family.py) and [full counts](gap-family.txt).

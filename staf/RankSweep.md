# What if the lamps fire in sequence?

All 18 [seven-byte designs](RankCount.md) still distinguished the two weather orders when the lamps fired at different times. The original six-byte record could fail even when both candidate histories used the same lamp sequence.

| Timing choices | Six-byte record, shared order | Six-byte record, separate orders | Any of the 18 seven-byte designs |
|---|---:|---:|---:|
| Forward or reverse | 87 | 87 | 0 |
| All 24 permutations | 88 | 88 | 0 |
| Four times with repeats | — | 88 | 0 |
| Five times with repeats | — | 88 | 0 |

Each entry counts distinct opposing candidate pairs out of 9,216 that admit at least one common observation. A dash marks a comparison outside the plan. The full 64-byte record had zero overlaps throughout. These are possibilities under bounded errors, not probabilities.

The four times are 15, 85, 155 and 225 seconds after the skip. The fifth time is 120 seconds. All readings under one lamp share its time. Within a pair the histories can differ in surface, material and physical update schedule. We held the gain at one and allowed independent brightness errors up to 1% before rounding to linear bytes.

For example, collect both histories in reverse order. Surface 0 under AB and surface 10 under BA can both give (61,62,62,61,62,62) in the original six positions, using candidate 0 and candidate 1 respectively. The [report](rank-sweep.txt) gives the lamp assignments and witness codes for each condition.

The [calculation](rank_sweep.py) forms the set of candidate pairs compatible with each choice of times under each lamp. Intersect the four sets to enforce a complete assignment. Take the union over allowed assignments. An independent check tracks which times each explanation has used, and a small counterexample tests why allowing repeats can change feasibility. The [plan](RankSweepPlan.md) covers the inspected synthetic panels. The [next check](RankEnvelope.md) removes even the constraint tying sites under a single lamp.

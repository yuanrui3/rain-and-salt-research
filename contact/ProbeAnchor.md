# Two calibration readings resolve every local level ambiguity

A reader that knows the neighborhood but lacks the [reliable site label](ProbeLabel.md) can instead use two readings at known levels, 5 and 13 out of 16. The unknown site must stay fixed throughout. Both readings are taken directly from the material at controlled levels, before measuring an unknown level. Sending those levels through an unknown wash history would change the problem.

| Eight-bit material, ±1 code | Conflicting site pairs | Minimum left after one reading | Successful two-level lists out of 136 |
|---|---:|---:|---:|
| Neural | 969 | 8 | 22 |
| Analytic | 977 | 7 | 21 |
| Linear | 0 | 0 | 136 |

For both spatial materials, 5 and 13 were the lexicographically first successful pair. The linear control requires no calibration. This test concerns recovery of the level. Some sites could remain indistinguishable if the ambiguity never changes the answer.

## Why two suffice and one fails

For any pair of candidate sites that could give a common reading at different target levels, a calibration level separates the sites exactly when their predicted codes differ by more than two. If every chosen calibration fails to separate that pair, the error intervals overlap at each reading. Independent allowed errors can then produce a common transcript. Conversely, separating every conflicting pair rules out every alternative target level, since known-site recovery already holds.

We counted unresolved pairs for all 131,072 subsets in each mode. A subset fails on an edge exactly when all its separating levels fall in the complement. A subset-sum transform gave these counts. We checked each one with unions of edge bit masks and verified the joint reading intervals directly for the first best list.

A single unknown level with two calibrations costs 24 reading bits versus 11 with a supplied label. Both methods assume a known center and calibrated site table. The readings can be reused while the site and material remain fixed. This is a synthetic observability test, with no evidence that a real sensor can set the two required levels. See the [plan](ProbeAnchorPlan.md), [implementation](probe_anchor.py) and [full counts](probe-anchor.txt).

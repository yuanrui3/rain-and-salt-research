# The same bit width can support better transfer

A restart chosen for one surface can lose its guarantee when the microscopic pattern changes. Keeping the [phase-100 representatives](PatchNormal.md) fixed, every one of the 21 nonsingleton families exceeded its roughness cap on at least one of three other phases. The errors were small. Exact restarts missed by at most one byte level, and one-level restarts by at most two.

| Source roughness cap | Phase | Roughness violations | Normal violations | Either | Maximum angle |
|---:|---:|---:|---:|---:|---:|
| 0 | 100 | 0 | 5 | 5 | 0.02160° |
| 0 | 0 | 21 | 8 | 21 | 0.01854° |
| 0 | 142 | 20 | 6 | 20 | 0.01454° |
| 0 | 251 | 18 | 5 | 19 | 0.02081° |
| 1 | 100 | 0 | 0 | 0 | 0.06210° |
| 1 | 0 | 15 | 0 | 15 | 0.06772° |
| 1 | 142 | 19 | 0 | 19 | 0.06434° |
| 1 | 251 | 16 | 0 | 16 | 0.07194° |

A family fails if any candidate, minute, centre or material exceeds the stated tolerance. Normal errors use the same cap on each packed component. Their maximum was one level in every row. The angles compare unrounded vectors. Among families passing both source criteria, 16 failed a target at cap zero and 21 at cap one.

## Which information could a new index preserve?

| Exact sequence to preserve | Minimum messages | Median | Maximum | Maximum bits |
|---|---:|---:|---:|---:|
| Joint bytes at phase 100 | 1 | 1,015.5 | 6,355 | 13 |
| Joint bytes across four phases | 1 | 1,017.5 | 6,385 | 13 |
| Frost codes across all sampled times | 1 | 1,030 | 6,472 | 13 |

Within every nonsingleton family the four-phase sequence distinguished more states than the source alone. The frost sequence distinguished still more. Neither increase cost an extra fixed-width bit in any family. This permits a different assignment of messages. It does not recover information from the old index after saving.

Here the heat trajectory fixes coverage. Storing a class identifier for the entire frost sequence therefore supports all four phases and any other deterministic material using just those codes, known coordinates and known coverage at the same sample times. The conditional counts exclude the mapping tables and assume this particular forecast. A [local decoder](PatchLocal.md) removes the need for those tables. They do not imply that material changes are visually detectable.

## Checks

The zero-error source assignment uses the first candidate in each equal-response run. For positive tolerance it uses the furthest feasible centre. An initial test assumed the latter rule also at zero and stopped. The corrected [independent check](test_patch_phase.py) follows the original tie rule, reconstructs the physical samples, calculates scalar material signatures and uses cross and dot products for the angles. The original measurements were unchanged.

[Plan](PatchPhasePlan.md) · [Computation](patch_phase.py) · [Results](patch-phase.txt)

The phase rows give cap, phase, violation counts, maximum channel errors and maximum angle. New failures count roughness and either criterion. Examples list phase, branch, material index, minute, candidate, centre, original and replay bytes. Indexing starts at zero except for minute. The last rows compare exact sequence counts and report how many families still have more frost than joint signatures.

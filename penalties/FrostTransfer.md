# The two endpoint grids missed a failure between them

The [combined test](FrostShared.md) decided every comparison with eight or sixteen frost bits. On the seven intermediate grids it left **24 comparisons unresolved on 20 distinct storm pairs**. Every definite decision matched the measured label, yet one numerical interval missed the measured gap. The decision threshold and interval were left unchanged.

## Results by precision

Each row uses the same 164 synthetic pairs. We compare the higher and lower training weights on the RMS drift of roughness and normal contrasts. A pair changes if either ranking differs from continuous frost. The first three counts give the remaining uncertainty after the signed derivative calculation, cancellation within each arm and matching signed counts between arms. The next two give final definite decisions. The last column counts definite joint decisions where at least one new channel label was ambiguous.

| Bits | Signed | Within | Between | Agreement | Change | Actual changes | Unresolved changes | Unresolved agreements | Ambiguous channel |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 9 | 53 | 21 | 3 | 91 | 70 | 71 | 1 | 2 | 0 |
| 10 | 37 | 23 | 4 | 87 | 73 | 74 | 1 | 3 | 2 |
| 11 | 24 | 18 | 8 | 107 | 49 | 55 | 6 | 2 | 0 |
| 12 | 14 | 13 | 6 | 110 | 48 | 54 | 6 | 0 | 2 |
| 13 | 7 | 7 | 3 | 121 | 40 | 42 | 2 | 1 | 1 |
| 14 | 0 | 0 | 0 | 135 | 29 | 29 | 0 | 0 | 0 |
| 15 | 0 | 0 | 0 | 146 | 18 | 18 | 0 | 0 | 0 |

Of the 24 unresolved comparisons, 16 actually changed and eight agreed. No prior definite decision was lost or reversed. No measured label was excluded. An interval can rule out the old label while allowing two replacements. For instance, when the original gap is strictly positive beyond the tie band, an interval containing only negative and tied labels establishes a change.

## Numerical exception

At thirteen bits the normal gap was zero, below its computed lower bound by about 6.79 × 10⁻¹⁷. Both values remained inside the tie band. The [independent audit](FrostGapAudit.md) reproduced the missed zero and tested a separate exact simplification. This failure prevents treating the numerical routine as a guaranteed enclosure.

The [design](FrostTransferPlan.md) preceded this transfer check. The grid-specific change counts were known from the [precision sweep](FrostDepth.md). The [reader](frost_transfer.py) froze all intermediate decisions before replay and checked them against independent label enumeration. Run `python -B penalties/test_frost_transfer.py`. These are repeated comparisons on the same inputs. The method was developed on the endpoint grids.

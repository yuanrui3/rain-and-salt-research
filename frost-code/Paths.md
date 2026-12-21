# Were the same eleven splits affected twice?

Only five were. Rounding continuous frost to eight bits reversed the roughness and normal drift rankings together on [11 of 32 alternative splits](../fold-choice/Precision.md). Discarding the low bit then reversed both rankings on [11 splits](DriftResults.md). The two sets overlap on splits **6, 15, 20, 21 and 22**.

![Thirty-three columns show drift rankings as frost changes from continuous to eight bits to seven bits. Five highlighted columns show both comparisons switching from higher to lower and back to higher.](paths.svg)

For each column we kept the same training assignments and the same 164 storm pairs. Up means the higher training weight gave more drift. Down means it gave less. The leftmost column is the original split. It and 12 alternatives kept both directions across all three precisions. An unchanged direction does not imply an unchanged amount of drift.

## Number of directions reversed at each step

Rows count channels that reversed on rounding to eight bits. Columns count channels that reversed on dropping the low bit. Each cell counts alternative splits. No comparison tied.

| Continuous to eight bits | Neither on the next step | One on the next step | Both on the next step |
|---|---:|---:|---:|
| Neither | 12 | 2 | 5 |
| One | 1 | 0 | 1 |
| Both | 3 | 3 | 5 |

Looking only at continuous and seven-bit frost would show matching directions in 17 alternatives. Five of those matches conceal two reversals. On all five, the higher weight raised both drift scores with continuous frost, lowered them with eight bits and raised them again with seven. A return to the original ordering cannot establish higher accuracy.

This is a retrospective join of two archived comparisons using assignment digests. It adds no new fit, storm or independent replication. Run `python frost-code/paths.py` to generate the figure and `python frost-code/test_paths.py` to check every arrow against the printed scores.

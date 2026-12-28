# Does storage change the fold sensitivity result?

[Plan](DriftOrderFoldsPlan.md) · [All scores](drift-order-folds.txt) · [Replay](drift_order_folds.py) · [Scalar verification](test_drift_order_folds.py)

In the [earlier comparison](DriftOrderArithmetic.md), nearest-even half storage kept the direction of the normal drift comparison on the original split. We repeated those paths on all 32 [training fold reassignments](../fold-choice/Plan.md). The storms, objectives, coverage gates and 16 registered sites stayed fixed. The input to rounding here is the predicted normal from the eight-bit frost readout.

| Operation after nearest half storage | Lower | Tied | Higher | Changed normal labels | Changed joint decisions |
| --- | ---: | ---: | ---: | ---: | ---: |
| Normalize in binary32 | 14 | 0 | 18 | 0 | 0 |
| Normalize in binary32 and repack | 13 | 0 | 19 | 1 | 0 |
| Normalize in half | 14 | 0 | 18 | 0 | 0 |
| Keep raw half | 13 | 0 | 19 | 1 | 0 |

Lower means the higher training weight gave smaller RMS drift than main. We classify differences within ±10⁻⁹ as ties. Changes are relative to the original binary64 output on the same reassignment. The table excludes assignment 0, where all paths preserve the original higher normal drift.

Only assignment 29 changed direction. Its binary64 normal drift difference was −8.317 × 10⁻⁷. Raw and repacked half gave +1.030 × 10⁻⁶. Roughness drift was lower on this assignment. Consequently the joint finding of lower ice drift together with higher roughness and normal drift remained absent. The same 18 reassignments met that joint condition across every tested path.

We verified all 165 archived fold scores before comparing arithmetic, then checked individual operations against exact scalar rounding intervals and recomputed the scores from separate schedule increments. These reassignments reuse the same inspected training pairs. They give no estimate of a reversal frequency on new storms.

[Why did repacking reproduce the raw result?](DriftOrderProjection.md)

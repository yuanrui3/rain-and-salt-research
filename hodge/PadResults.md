# Can edge copies change the lighting comparison?

**0 of 16 placements changed their four-win decision.** The original encoder gave Linear four wins at 12 placements. Ignoring repeated samples in the palette objective gave it four wins at 12. The counts of passes lost and gained were 0 and 0, respectively.

The [intervention](PadPlan.md) keeps all 672 bytes of capacity, both mappings and the physical sites fixed. It changes how scalar palettes are chosen on partial blocks. Across all four corner placements both representations kept identical bytes, as predicted by equal multiplicities. The earlier decision at the original corner stands.

## Paired comparisons

Each cell counts placements. Read the arrow from counting copies to ignoring copies. Linear wins when its error in the signed stamp response is lower than Chart's by more than 1e−12. RMS differences below are Linear minus Chart.

At 5 mm under in-plane lights, the new differences ranged from -0.000925817117 to 0.000147790586. Both signs survived the intervention, so repeated weighting alone cannot explain the reversal.

| mm | Lamps | win → win | win → tie | win → loss | tie → win | tie → tie | tie → loss | loss → win | loss → tie | loss → loss |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | plane | 15 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| 0 | outside | 16 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 5 | plane | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 4 |
| 5 | outside | 16 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

## Where the decoded textures changed

Each triple counts changed scalar blocks out of 80, sites with any changed channel out of 221 and changed interior sites out of 165. A pass requires four wins at one placement. The last two columns refer to whether copies count in the objective. The allocated border remains filled in both versions.

| x | y | Linear | Chart | With copies | Without copies |
|---|---|---|---|---|---|
| 0 | 0 | 0 / 0 / 0 | 0 / 0 / 0 | fail | fail |
| 0 | 1 | 3 / 14 / 6 | 4 / 7 / 3 | fail | fail |
| 0 | 2 | 1 / 11 / 5 | 2 / 22 / 13 | pass | pass |
| 0 | 3 | 0 / 0 / 0 | 0 / 0 / 0 | pass | pass |
| 1 | 0 | 2 / 20 / 12 | 5 / 21 / 10 | pass | pass |
| 1 | 1 | 3 / 26 / 15 | 2 / 17 / 11 | fail | fail |
| 1 | 2 | 1 / 8 / 4 | 4 / 21 / 12 | pass | pass |
| 1 | 3 | 0 / 0 / 0 | 1 / 8 / 4 | pass | pass |
| 2 | 0 | 0 / 0 / 0 | 0 / 0 / 0 | pass | pass |
| 2 | 1 | 0 / 0 / 0 | 5 / 25 / 12 | pass | pass |
| 2 | 2 | 2 / 12 / 4 | 6 / 33 / 18 | pass | pass |
| 2 | 3 | 0 / 0 / 0 | 0 / 0 / 0 | pass | pass |
| 3 | 0 | 0 / 0 / 0 | 0 / 0 / 0 | pass | pass |
| 3 | 1 | 1 / 8 / 4 | 4 / 13 / 5 | fail | fail |
| 3 | 2 | 1 / 10 / 6 | 1 / 10 / 7 | pass | pass |
| 3 | 3 | 0 / 0 / 0 | 0 / 0 / 0 | pass | pass |

The [archive](pad.txt) gives both RMS errors and their difference before and after the change. A second reader checked decoded samples and a separate quadrature checked the footprint. All original errors matched the [original archive](block.txt) within 1e−12. These are dependent placements of one synthetic surface at eight seconds. They give no estimate of how often a viewer notices a difference.

Run `python -B hodge/pad_score.py` to reproduce the archive and `python -B hodge/test_pad_report.py` to verify the report.

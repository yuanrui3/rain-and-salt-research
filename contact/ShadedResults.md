# Exact history labels for a final roughness difference

The [protocol](ShadedPlan.md) uses 16 sites per row. Each site has a separate table and the same state-only baseline of 32,641 labels (15 bits). The last column counts entries within 10⁻¹² of a rounding boundary out of 4,096.

| Decoder | Output bits | Min labels | Median | Max | Fixed-width bits × sites | Above 15 | Near boundary |
|---|---:|---:|---:|---:|---|---:|---:|
| neural | 8 | 174166 | 959762.0 | 1214305 | 18 bits × 1, 19 bits × 1, 20 bits × 8, 21 bits × 6 | 16 | 0 |
| neural | 12 | 4074714 | 4857635.5 | 5165071 | 22 bits × 2, 23 bits × 14 | 16 | 0 |
| analytic | 8 | 270526 | 967632.0 | 1215887 | 19 bits × 2, 20 bits × 7, 21 bits × 7 | 16 | 0 |
| analytic | 12 | 3809934 | 4814813.0 | 5151203 | 22 bits × 3, 23 bits × 13 | 16 | 0 |
| base | 8 | 235340 | 235340.0 | 235340 | 18 bits × 16 | 16 | 0 |
| base | 12 | 1268040 | 1268040.0 | 1268040 | 21 bits × 16 | 16 | 0 |

The eight-bit neural output met the strict majority criterion (16 of 16 sites).

Each label describes a prescribed update sequence for any starting pair. Counts exclude the known decoder and do not measure file size, visual sensitivity or changes under natural weather.

Run `python contact/shaded_score.py` from the repository root.

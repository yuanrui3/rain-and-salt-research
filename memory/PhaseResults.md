# Does one alignment work for every reading?

**The 16 fractional bit test failed.** With midpoint cuts and the ordinary zero offset, rounding shifted 190 of 2,048 labels. Across solver steps 8 of 1,024 histories had different codes. Of the 1,024 comparisons of weather order at a fixed step, 21 lost their separation. No phase preserved all labels.

The [earlier bound](MarginResults.md) required protection against every error up to half a spacing. The [grid experiment](PhasePlan.md) applies a single rounding rule to all 512 synthetic training nights. Both use the same five-bit table partition. The input precision b is separate from the bits stored per label.

The first three counts use zero offset. Shifted compares each reading to its own nominal label. Changes compares the two solver steps after rounding, including any existing differences. Merged counts losses of order separation. Before rounding those three counts were 0, 2 and 0.

Passing length measures the fraction of a full spacing over which all nominal labels survive. Any includes isolated offsets. All excludes even a single failing offset. Lengths are rounded to nine decimal places. The [archive](phase.txt) stores exact fractions and the zero-offset decision separately.

## Midpoints

| b | Shifted | Changes | Merged | Passing length | Any | All |
|---:|---:|---:|---:|---:|---|---|
| 12 | 725 | 11 | 73 | 0.000000000 | no | no |
| 13 | 478 | 10 | 43 | 0.000000000 | no | no |
| 14 | 460 | 4 | 45 | 0.000000000 | no | no |
| 15 | 380 | 7 | 27 | 0.000000000 | no | no |
| 16 | 190 | 8 | 21 | 0.000000000 | no | no |
| 17 | 80 | 4 | 10 | 0.000000000 | no | no |
| 18 | 48 | 4 | 8 | 0.000000000 | no | no |
| 19 | 28 | 4 | 6 | 0.000000000 | no | no |
| 20 | 7 | 3 | 3 | 0.000000000 | no | no |
| 21 | 5 | 3 | 2 | 0.000000000 | no | no |
| 22 | 2 | 2 | 2 | 0.056145582 | yes | no |
| 23 | 1 | 3 | 1 | 0.759466969 | yes | no |
| 24 | 0 | 2 | 0 | 1.000000000 | yes | yes |

## Original upper readings

| b | Shifted | Changes | Merged | Passing length | Any | All |
|---:|---:|---:|---:|---:|---|---|
| 12 | 725 | 11 | 72 | 0.000000000 | no | no |
| 13 | 481 | 13 | 46 | 0.000000000 | no | no |
| 14 | 474 | 10 | 46 | 0.000000000 | no | no |
| 15 | 391 | 14 | 27 | 0.000000000 | no | no |
| 16 | 197 | 13 | 21 | 0.000000000 | no | no |
| 17 | 89 | 11 | 11 | 0.000000000 | no | no |
| 18 | 57 | 14 | 9 | 0.000000000 | no | no |
| 19 | 46 | 15 | 9 | 0.000000000 | no | no |
| 20 | 22 | 17 | 7 | 0.000000000 | no | no |
| 21 | 18 | 15 | 5 | 0.000000000 | no | no |
| 22 | 18 | 15 | 6 | 0.000000000 | no | no |
| 23 | 16 | 18 | 5 | 0.000000000 | no | no |
| 24 | 18 | 19 | 5 | 0.000000000 | no | no |

The direct nearest-point check included each breakpoint and a point in every intervening arc. A separate integer replay verified the zero-offset counts. This is a sensitivity calculation on the same training readings. A uniform phase need not describe a device or a game, and a changed label need not cause visible error.

Run `python -B memory/phase_score.py` and `python -B memory/test_phase_report.py`.

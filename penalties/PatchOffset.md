# A four-second shift breaks the minute guarantee

The [12-bit record](PatchCodec.md) preserved frozen status on every original minute mark. Sampling four seconds later in each minute made the continuous paths disagree on **2,883 of 11,017 possible depths** for at least one thaw event. Both paths used the same shifted clock. A [two-clock check](PatchClocks.md) tests asynchronous observations against an identical-depth control. No record, starting state or forcing changed between schedules.

| Solver | First maximizing offset | Mean depths with any disagreement | Maximum | Union over offsets | Depth/event pairs in union |
|---|---:|---:|---:|---:|---:|
| Continuous | 4 s | 2,112.53 | 2,883 | 7,090 | 144,636 |
| Ten-second | 20 s | 1,786.33 | 2,172 | 5,283 | 26,964 |

The first continuous disagreement occurred at second 1,604 on depth index 0 and event 18. The first ten-second disagreement was at second 1,630 on depth index 27 and event 18. The solver holds its state between completions. The cold control had no disagreements. These grid counts depend on the 26 synthetic rows per continuation and equal weighting of all 60 integer offsets.

## What if the observation clock is chosen later?

To guarantee the flag on every integer second, we must distinguish every pair of depths separated by a sampled melt boundary. Across both solvers this takes 9,417 representatives. Adding the existing one-level input tolerance at the original minute marks requires 9,554. Either way the index now takes **14 bits**, the same width as an uncompressed depth index. For the ten-second solver alone the combined requirement takes 6,622 representatives, or 13 bits. The test imposes no new off-minute shading constraint.

For each pair of melt times we counted the offset residues between crossings. The [independent check](test_patch_offset.py) groups grid depths by the sequence of thresholds already passed, checks actual solver states around the first differing second and solves the interval cover in reverse.

[Plan](PatchOffsetPlan.md) · [Calculation](patch_offset.py) · [Results](patch-offset.txt)

Summary rows give solver step, weather, union counts for depths and depth/event pairs, first second and indices (−1 if absent), then counts and widths for all-offset flags alone and with the joint minute shading-input constraint. Two stats rows give offset-zero count, first maximizing offset, mean and maximum for depths then pairs. Remaining rows list both counts by offset. The final row combines solvers and weather.

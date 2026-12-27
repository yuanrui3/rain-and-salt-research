# Which roughness decisions survive storage?

Suppose two roughness readings differ by exactly 1/4096. They pass the [clear material check](ClearMaterial.md) because only a larger difference fails. After storing the readings as normalized 16-bit integers, the same pair can fail. Is that decision lost forever?

In the [planned grid test](RoughnessPlan.md), comparing the decoded UNORM16 values gives 131,010 wrong decisions. A rule that knows the source grid can reduce this to **four**, or avoid every error by deferring **eight** ordered inputs. The distinction matters when choosing what to save for a later audit.

## What the table measures

Each source value is an integer from 0 through 65,536 divided by 65,536. We count all 4,295,098,369 ordered pairs once. Exactly 4,292,935,920 exceed the tolerance. We store both values in the same format, rounding to nearest with ties to even. We compare decoded values exactly, including the denominators 255 and 65,535 for the unsigned normalized formats.

| Format | Distinct values | False alarms | Misses | Ambiguous inputs | Fewest forced errors |
|---|---:|---:|---:|---:|---:|
| Binary32 | 65,537 | 0 | 0 | 0 | 0 |
| Binary16 | 7,169 | 279,584 | 567,268 | 4,138,876 | 846,578 |
| UNORM8 | 256 | 69,360 | 14,717,154 | 50,364,677 | 2,162,449 |
| UNORM16 | 65,536 | 131,010 | 0 | 8 | 4 |

A false alarm means only the decoded difference exceeds the tolerance. A miss means only the source difference exceeds it. Group source pairs by the two stored codes. When both answers occur in one group, all its inputs are ambiguous. Deferring every such group is necessary and sufficient to guarantee zero errors on this grid using only the codes. If an answer is compulsory, picking the more common answer in each group minimizes the total errors. Each tie contributes half the group size.

## Why eight inputs matter

This explanation follows the census. For UNORM16, the unrounded code of index j is j − j/65,536. Indices through 32,768 round to themselves, including the midpoint tie. Higher indices round to j − 1. Only code 32,768 has two possible sources, 32,768 and 32,769. The two possible decisions disagree only when the other index is 32,752 or 32,785. Either reading can come first. This gives four stored pairs with two source pairs each. Each pair of alternatives has one pass and one failure.

The decoded tolerance admits code gaps through 15 because 16/65,535 exceeds 1/4096. A source gap of 16 produces a false alarm unless it spans the rounding step. Of 65,521 increasing pairs at that gap, 16 span the step. Counting both orders gives 2 × (65,521 − 16) = 131,010. Larger gaps shrink by at most one, so there are no misses.

The same approach gives little relief for binary16. The ordinary decoded test makes 846,852 errors, just 274 more than the minimum. Preserving exact decisions here would require additional information or deferrals. Real roughness values need not lie on this grid. These counts say nothing about visible differences, material frequencies or the accuracy of a trained model.

## Reproduction

Run `python -B intervention/test_roughness.py` from the repository root. The [integer counter](roughness.py) groups contiguous source intervals by their code. It counts pairs on either side of the threshold by summing integer ramps. The [independent check](test_roughness.py) casts the grid with NumPy and visits every passing source pair. Every ambiguous group contains a pass. Multiplying the two code frequencies gives the full size of each visited group. A separate search counts decoded passes, including misses in groups containing no source pass. The check also verifies the four ambiguous UNORM16 code pairs and the table above.

A [follow-up across 13 grids](Resolution.md) shows why the UNORM16 result depends on source resolution. With one extra source bit, the minimum rises from four to 131,048 errors on the larger grid.

The [registered patch check](PatchDecision.md) removes the assumption of a known input grid. It uses the full rounding intervals to determine which decisions remain certain.

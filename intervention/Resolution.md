# One extra source bit changes what can be recovered

The [first roughness census](Roughness.md) found just eight ambiguous ordered inputs when storing a grid with 16 fractional bits in UNORM16. This is a special alignment. With 17 source bits, the same storage format and threshold leave 524,168 inputs ambiguous. A decoder that must never err using only the two codes and knowledge of the grid would have to defer 393,060 of the 8,518,689 original passes, about **4.61%**. With 24 bits that share is about **3.13%**.

## Fixed storage, changing source grid

This [follow-up](ResolutionPlan.md) uses every ordered pair from each grid with equal weight. A source with b fractional bits has 2ᵇ + 1 values including both endpoints. The first four rows have false alarms even though each occupied code identifies one source value. A decoder that knows the grid can correct all of them. From 17 bits on, every false alarm belongs to a group containing both original decisions.

The decoded test compares the code difference divided by 65,535 to 1/4096. False alarms and misses refer to that test. Ambiguous inputs count all original pairs in mixed groups. The minimum counts errors under the best compulsory decision per group. Deferred passes count only original passes in those groups, divided in the final column by **all original passes**. These are counts of constructed pairs, never probabilities for a real scene.

| Bits | Total | Passes | False alarms | Misses | Ambiguous | Minimum | Deferred passes | Share |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 12 | 16,785,409 | 12,289 | 8,190 | 0 | 0 | 0 | 0 | 0.000000% |
| 13 | 67,125,249 | 40,959 | 16,378 | 0 | 0 | 0 | 0 | 0.000000% |
| 14 | 268,468,225 | 147,445 | 32,754 | 0 | 0 | 0 | 0 | 0.000000% |
| 15 | 1,073,807,361 | 557,001 | 65,506 | 0 | 0 | 0 | 0 | 0.000000% |
| 16 | 4,295,098,369 | 2,162,449 | 131,010 | 0 | 8 | 4 | 4 | 0.000185% |
| 17 | 17,180,131,329 | 8,518,689 | 393,060 | 0 | 524,168 | 131,048 | 393,060 | 4.614090% |
| 18 | 68,720,001,025 | 33,812,545 | 1,310,036 | 0 | 2,096,672 | 786,276 | 1,310,036 | 3.874408% |
| 19 | 274,878,955,521 | 134,725,761 | 4,715,736 | 0 | 8,386,688 | 3,669,272 | 4,715,736 | 3.500248% |
| 20 | 1,099,513,724,929 | 537,854,209 | 17,814,128 | 0 | 33,546,752 | 15,725,424 | 17,814,128 | 3.312074% |
| 21 | 4,398,050,705,409 | 2,149,319,169 | 69,158,880 | 0 | 134,187,008 | 64,998,368 | 69,158,880 | 3.217711% |
| 22 | 17,592,194,433,025 | 8,593,081,345 | 272,440,256 | 0 | 536,748,032 | 264,186,816 | 272,440,256 | 3.170461% |
| 23 | 70,368,760,954,881 | 34,363,934,721 | 1,081,370,496 | 0 | 2,146,992,128 | 1,065,133,952 | 1,081,370,496 | 3.146818% |
| 24 | 281,475,010,265,089 | 137,438,957,569 | 4,308,700,928 | 0 | 8,587,968,512 | 4,277,309,184 | 4,308,700,928 | 3.134992% |

## Why inspect one code gap?

Write N = 2ᵇ. A gap of g between rounded codes constrains the absolute difference of the source indices to the interval from (g − 1)N/65,535 through (g + 1)N/65,535, since each rounding error is at most half a code. For these grids the integer part of 16N/65,535 is exactly N/4096. Thus a code gap of 15 or less always passes the source test. A gap of 17 or more always fails it. Only gap 16 can mix the two decisions. The decoded test always fails that gap. This proves the absence of misses for this range of grids.

The [counter](resolution.py) finds integer endpoints of the rounding cells, including ties to even. At gap 16 it groups repeated cell shapes and counts the passing partners of each index in the first cell. The [second method](test_resolution.py) binary searches the forward quantizer, then counts rectangles across all possible passing gaps by inclusion and exclusion. Run `python -B intervention/test_resolution.py` from the repository root to check both methods and the table.

These results depend on the source support. Applying the 16-bit correction to arbitrary material values would require separate evidence that the capture actually used that grid.

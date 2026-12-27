# What is one level of roughness error worth?

In the [finite cold restart families](PatchWitness.md), exact prediction required up to **13 extra bits**. Allowing one byte level of absolute error at each output reduced that maximum to **5 bits**. The decoder knows the family, starting heat, packed surface, weather, query times, sites and materials. It may use free lookup tables. These are conditional message costs for a fixed forecast, excluding the cost of that side information.

| Error cap | Optimal messages min / median / max | Maximum optimal bits | Uniform bits median / max among successes | Uniform failures | Strict savings among successes |
|---:|---:|---:|---:|---:|---:|
| 0 | 1 / 1,015.5 / 6,355 | 13 | 16 / 16 | 2 | 19 |
| 1 | 1 / 3.5 / 20 | 5 | 6 / 6 | 0 | 21 |
| 2 | 1 / 2 / 9 | 4 | 3.5 / 5 | 0 | 15 |
| 4 | 1 / 1 / 5 | 3 | 0 / 4 | 0 | 10 |
| 8 | 1 / 1 / 3 | 2 | 0 / 3 | 0 | 3 |
| 16 | 1 / 1 / 2 | 1 | 0 / 1 | 0 | 0 |

All 26 families are retained, including five singletons. One record must support both materials, all 16 centres and every minute of the 184-minute cold continuation. Uniform coding partitions [0,1] into equal rime bins with 0 through 16 bits. We give each bin its best output-wise midpoint. Even at 16 bits two families fail exact recovery. Each family includes the original continuous rime in addition to its admitted grid values. The 16-bit bins distinguish the grid points from each other but can group an original value with a grid point.

## Why the message count is optimal

Order the admissible initial rime values from low to high. Every output coordinate is nondecreasing in this order. A set can share a record at integer tolerance t exactly when the largest coordinate range is at most 2t. A rounded midpoint gives a simultaneous prediction. The triangle inequality rules out every larger range. This criterion depends only on the two extremes, so the encoder can fill any holes between them.

Starting with the first candidate, take the longest feasible prefix and repeat on the remainder. The first candidate of each new group differs from the preceding group's first candidate by more than 2t somewhere. Monotonicity extends that separation to all earlier starts. Thus every group start requires a distinct message even for a code whose classes need not be intervals. The construction meets this lower bound. Round the base-two logarithm of the count up to obtain fixed-width bits.

## Checks and limits

The [independent check](test_patch_bits.py) reconstructs the minute-by-minute frost codes by interpolating the two scalar endpoint trajectories, checks every response change and rebuilds the roughness tables. A dynamic program over prefixes checks the number of messages. The earliest feasible start for each last interval minimizes the preceding cost because prefix costs cannot decrease. Exact counts also match the number of distinct response sequences. The uniform test checks both sides of each successful bit threshold and the finest bins for failures.

A midpoint sequence need not be physically realizable. The [physical restart test](PatchRestart.md) requires a single state per message. A different forecast can change the required partition. One code level has no established perceptual significance here. These results alone give no package-size or frame-time estimate.

[Plan](PatchBitsPlan.md) · [Calculation](patch_bits.py) · [Results](patch-bits.txt)

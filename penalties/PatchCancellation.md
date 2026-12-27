# Ten storm pairs explain the roughness reversal

A higher training penalty increased mean roughness error in individual histories but decreased error in the wet-first minus dry-first contrast. **Ten of 164 pairs had both changes together.** In the overall mean, these ten contributed a decrease of 52.12 millionths in contrast error. The remaining 154 contributed an increase of 36.75 millionths. Both terms use 164 as the denominator.

| Endpoint error at higher weight | Smaller contrast error | Tied | Larger contrast error |
|---|---:|---:|---:|
| Smaller | 7 | 0 | 3 |
| Tied | 0 | 132 | 0 |
| Larger | 10 | 0 | 12 |

We used the original training predictions, both schedules and 16 fixed material sites. Ties use an absolute tolerance of 10⁻⁹. With predictions held fixed, removing any single storm kept both pooled signs. The mean endpoint increase ranged from 39.46 to 60.81 millionths and the mean contrast decrease from 4.81 to 24.85 millionths.

## Accounting for the difference

At one site under one schedule let a and b be the signed prediction errors of the two histories. Write E for their mean length and C for the length of their difference. The triangle inequality gives a nonnegative cancellation term K = 2E − C. For scalars it equals twice the smaller magnitude when the errors have the same sign and zero otherwise. For vectors it equals

    2 (‖a‖ ‖b‖ + a·b) / (‖a‖ + ‖b‖ + ‖a−b‖)

when the denominator is positive and zero otherwise. The identity holds after averaging. We computed both forms separately.

| Channel | Change in 2E | Change in K | Change in C |
|---|---:|---:|---:|
| Thickness | −68.58 | −69.87 | +1.28 |
| Roughness | +102.73 | +118.10 | −15.37 |
| Normal | +7.44 | +6.94 | +0.50 |

Entries are higher minus lower in millionths of each channel’s units, rounded separately. Thickness uses millimetres. Normals use Euclidean distances. The roughness cancellation increased more than twice the endpoint error increased. For normals the increase fell short. These are distances between histories under one schedule at a time. [Cancellation between schedules](../material-modes/Alignment.md) concerns a different subtraction.

This retrospective breakdown reuses the original synthetic training pairs. It cannot establish how frequently the effect occurs outdoors.

[Plan](PatchCancellationPlan.md) · [Calculation](patch_cancellation.py) · [Independent check](test_patch_cancellation.py) · [Results](patch-cancellation.txt)

The report lists changes in 2E, K and C in original units, nine counts in row order, and the contrast contributions of the larger-endpoint, smaller-contrast group and its complement. Omission ranges give the low and high changes in E then C.

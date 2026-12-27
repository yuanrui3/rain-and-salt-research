# The pattern of error changes which codes can be recovered

With one level of independent byte error, three roughness readings at every centre left [hundreds of ambiguous pairs](PatchNoise.md). Keeping the same error bound but fixing the offset over the three readings at each centre restored exact identification with **four centres**. Sharing the offset across space too reduced the requirement to **two centres**. These are common designs for the analytic and learned material, with material identity known. [Transferring the same coordinates](PatchTransfer.md) to two other phases broke exact identification.

| Three roughness readings | Ambiguous code pairs on the full patch, neural / reference | Largest gap | First smallest common set matching the full patch gap |
|---|---:|---:|---|
| Clean | 0 / 0 | 0 | 0 |
| One offset per patch | 0 / 0 | 0 | 2, 14 |
| One offset per centre | 0 / 0 | 0 | 1, 12, 14, 15 |
| Independent errors | 683 / 680 | 4 | 2 |

The final row reaches a weaker target. Even all centres cannot resolve every code under independent errors. The common design must attain each material's own full-patch maximum gap. The [earlier clean test](PatchRead.md) required every distinction, which is equivalent here only because the clean gap is zero.

A smaller number of ambiguous pairs can coexist with the same largest gap. With only the current roughness reading, tying the offsets across centres reduced the neural count from 733 to 21 and the reference count from 730 to 15. Codes 4 and 9 remained compatible in both. Even with three readings and patch-wide calibration the normal channels alone still left 168 and 180 pairs, respectively.

## How the check works

Each component has an unknown integer offset of −1, 0 or 1, followed by clipping. Two candidate codes can explain one observation using different offsets. For each code pair and component we record the centres matched by each of nine offset pairs. With a shared bias, one pair must work at all selected centres. With local biases it may vary by centre. A design fails if any pair farther apart than the target gap can match on the chosen set. Every subset of a failing set also fails.

The [independent search](test_patch_bias.py) packs the clipped readings into signatures, represents code pairs as bits and enumerates centre combinations in order of size through the first successful size, including ties. Clipping matters. The sequences (0,0,1) and (0,1,2) have a nonconstant difference, yet applying −1 to the second and clipping gives the first. All comparisons are controlled alternatives on a uniform synthetic frost patch. The assumed calibration structure would need a separate measurement in an actual capture pipeline.

[Plan](PatchBiasPlan.md) · [Calculation](patch_bias.py) · [Results](patch-bias.txt)

Each heading lists channel, continuation radius, offset sharing, minimum site count, number of optima and first optimum. Each material row gives ambiguous pair count, gap and a widest pair for the full patch, then the same three fields on the first local optimum. A dash marks an empty pair set.

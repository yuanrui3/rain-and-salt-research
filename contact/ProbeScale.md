# Matching the input error reverses the storage comparison

At 24 bits per site, [allowing one error step per stored channel](ProbeJoint.md) favored 24-bit roughness over three eight-bit channels. That convention gave roughness a much smaller perturbation. Here we perturb each normalized input by the same bound **before** rounding. With error up to 1/255, roughness alone failed in every neural neighborhood. The three-channel layout passed 116 of 221.

| Error in units of 1/1020 | Neighborhood collisions, scalar | Three channels | Global collisions, scalar | Three channels |
|---:|---:|---:|---:|---:|
| 0 | 0 | 2 | 0 | 16 |
| 1 | 2,018 | 15 | 60 | 32 |
| 2 | 3,578 | 59 | 61 | 48 |
| 4 | 5,741 | 258 | 62 | 60 |
| 8 | 8,194 | 1,240 | 63 | 67 |

Each entry counts ambiguous unordered pairs of levels. Neighborhood counts sum over 221 centers, each including its in-grid axial neighbors. Global counts use one set of sites and have at most 136 pairs. With no input error the scalar layout won both comparisons. At the first positive bound the ranking reversed in both. At the highest bound the global ranking reversed again. No tested allocation guaranteed global recovery at a positive bound. Across all ten pairs of layouts, six local comparisons and nine global comparisons reversed at least once when ties were skipped. The [ordering check](probe_order.py) reports [every tie and reversal](probe-order.txt).

## What extra precision cannot fix

At 1/255 error, unrounded scalar readings already had 5,741 neighborhood collisions. The joint input had 135 before rounding and 258 after eight-bit quantization per channel. Increasing roughness precision at the expense of slope precision gave 433, 1,442 and 2,872 collisions for 12/6/6, 16/4/4 and 20/2/2 respectively. At this error bound the equal split gave the fewest neural neighborhood collisions among the five layouts. At the largest bound, however, it also failed at 19 of 221 **known** sites where the scalar still passed.

We matched bounds on normalized channels. The slopes use a different scale from roughness. These numbers do not represent calibrated measurement uncertainty. The method uses closed intervals on exact binary64 inputs and checks the same pair of sites in all channels. All unrounded collisions persisted after rounding. Both evaluators produced the same quantized endpoints. See the [protocol](ProbeScalePlan.md), [interval test](probe_scale.py), [rational check](test_probe_scale.py) and [all allocations](probe-scale.txt).

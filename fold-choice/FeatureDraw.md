# Changing the feature draw can reverse the shading result

Even with the original fold assignment, only **6 of 16** new feature draws reproduced the original combination of lower thickness drift and higher drift in both eight-bit shading channels. Every draw reduced thickness drift. With predictions fixed, [omitting one scored pair](FeatureOmit.md) could reverse at least one eight-bit comparison in 20 of the 64 combinations across partitions. The cost in shading stability depended on which nonlinear features the fit could use.

We repeated the [fold comparison](Results.md) on the same 164 synthetic weather pairs. Each row in the [table](feature-draw.txt) holds the feature draw and training partition fixed while increasing the interaction weight. Drift measures how much the wet-first minus dry-first effect changes when the update moves from early to late. Contrast error instead measures distance from the ten-second reference. Both use mm for thickness. The [plan](FeatureDrawPlan.md) fixed the draws and partitions after the earlier analysis and before this sweep. The old seed reproduced the archived scores and is excluded.

| Partition | Original direction with eight-bit frost | Same direction with continuous frost |
|---|---:|---:|
| Original | 6/16 | 3/16 |
| 1 | 8/16 | 5/16 |
| 2 | 9/16 | 5/16 |
| 3 | 9/16 | 3/16 |

## What stays stable

The higher weight reduced thickness drift in **64 of 64** combinations. It reduced mean absolute thickness contrast error in 60 and increased it in four. Yet both fitted variants had larger absolute contrast error than the coarse solver in every combination. A more consistent answer across schedules can still be farther from the reference. Even [replacing both predictions with their midpoint](Midpoint.md) would leave both fits behind the coarse solver in every combination.

| Change under higher weight | Lower | Higher | Draws reversing sign across partitions | Draw share | Partition share | Remainder |
|---|---:|---:|---:|---:|---:|---:|
| Thickness drift | 64 | 0 | 0 | 21.2% | 45.1% | 33.7% |
| Eight-bit roughness drift | 29 | 35 | 15 | 31.3% | 4.2% | 64.5% |
| Eight-bit normal drift | 31 | 33 | 15 | 30.9% | 4.8% | 64.3% |
| Continuous roughness drift | 44 | 20 | 10 | 64.4% | 10.1% | 25.5% |
| Continuous normal drift | 45 | 19 | 10 | 59.0% | 13.6% | 27.4% |
| Absolute contrast error | 60 | 4 | 3 | 45.2% | 7.8% | 47.0% |

No changes tied within the specified tolerance. Shares describe squared variation of the signed changes across this grid. The remainder measures how much the draw and partition means together fail to explain. For example, partition means account for only 4.2% of eight-bit roughness variation, yet changing partitions reverses its direction for 15 of 16 draws. Averaging over draws hides those reversals.

The cells reuse weather histories and training data. These counts give no probability for new weather or a different neural material. Continuous frost still shows reversals. Quantization alone cannot explain all the sensitivity.

How often did the same comparison survive both choices of precision? In [a retrospective count](PairedDirection.md), 10 of the 64 comparisons showed higher roughness and normal drift at both precisions. Four kept that result after every single-pair omission from scoring. Twenty showed lower drift in both channels at both precisions and eleven kept that result after every omission. We held the fitted predictions fixed.

## Reproduction

Run `python -B feature_draw.py` in this directory and compare stdout to `feature-draw.txt`. Run `python -B test_feature_draw.py` to check the archived numbers independently. The latter uses decimal pair differences and rectangular second differences to recover the three shares from the rounded grid.

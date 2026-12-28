# A steadier ice simulation can still produce less stable shading

*Research brief · Synthetic pond study · [Full methods and limitations](ShortPaper.md) · [Design](../penalties/Plan.md) · [Reproduction](../reproduce.py)*

Suppose a player leaves a pond during a storm. The game can update the pond when the player opens a map or wait until just before the player returns. Should moving that update change how much the pond remembers about earlier rain?

**A stronger training penalty made the predicted effect of weather order on ice thickness steadier. Its effect on shading depended on the fit.** In the original comparison roughness and surface normals both became less stable. Across 16 further draws of model features, only one reproduced this combination under all four training partitions. The uncorrected solver remained more accurate on thickness than either fitted alternative in every one of those 64 comparisons.

## Two weather orders, two update times

Each of 164 synthetic storm pairs has a wet spell and a dry spell in opposite orders, followed by identical weather for 24 to 56 minutes. Each history starts that last interval from its own ten-second reference state. Both schedules take two steps. The intermediate update falls eight minutes after the start or eight minutes before the end.

At the end we subtract the dry-first prediction from the wet-first prediction. **Drift** measures how much this contrast changes between schedules, using a root mean square. **Error** averages the distance from each predicted contrast to the same reference. A simulator that forgets all prior weather has zero drift and can still be wrong.

A fitted correction adjusts the final heat and rime. The treatment raises the loss weight on the interaction between weather order and update timing from 1 to 9. A scaled control raises all original weights proportionally to match the new total. We fit on three folds and score the fourth, rotating through all four. The two histories, both schedules and all sites for each storm stay together.

## What changed in the original fit?

| Predictor | Thickness drift (µm) | Thickness error (µm) | Roughness drift (×10⁶) | Normal drift (×10⁶) |
|---|---:|---:|---:|---:|
| Lower weight | 1.279 | 1.630 | 660.49 | 101.93 |
| Higher weight | 1.178 | 1.632 | 769.80 | 120.34 |
| Scaled control | 1.302 | 1.632 | 697.81 | 106.08 |
| Uncorrected solver | 0.410 | 0.320 | 0.00 | 0.00 |

[Full scores](../penalties/weather.txt) retain the precision needed to distinguish the two errors displayed as 1.632. Normal drift measures Euclidean distance between vector contrasts. The unchanged frost codes of the uncorrected solver explain its zero shading drift. Its roughness contrast still had a mean error of 0.00030610.

The fixed neural material uses a frost value derived from both thickness and rime at 16 registered sites. We held coverage at the reference value and included uncovered sites. [Rime drift increased](../penalties/Stages.md) even as thickness drift fell. The increases in shading drift were already present with continuous frost. Rounding frost to eight bits amplified them. Only 12 of the 164 pairs showed lower thickness drift together with higher drift in both shading channels.

## Which findings survive another fit?

![Matched directions of change across 16 feature draws and four training partitions. Thickness drift fell in all 64 fits. Roughness drift rose in 35 and normal drift rose in 33.](pond-brief.svg)

The [feature experiment](../fold-choice/FeatureDraw.md) holds the storms fixed. Read down one column to change how storms are divided into training folds. Read across a row to change the 96 random nonlinear features available to the correction.

For **15 of 16 draws**, changing the partition changed whether the original three drift directions occurred together. Five draws reproduced that combination in one partition, seven in two, three in three and one in four. Comparing two partitions at fixed features gave different classifications in **52 of 96** comparisons. Comparing two feature draws at fixed partition gave different classifications in **250 of 480**. These are [overlapping comparisons](PondBriefPlan.md) of the same sample. They cannot estimate how often a new storm will behave this way.

Thickness contrast error decreased in 60 of 64 comparisons, unlike the small increase in the original fit. The original joint success criterion failed. For a game, keep the physical solver as a control and measure timing sensitivity again after the material and its storage format have been applied. This experiment uses previously examined simulated weather. It establishes neither physical realism nor a visible difference for players.

[Counts](pond-brief.txt) · [Figure and calculations](pond_brief.py) · [Independent checks](test_pond_brief.py)

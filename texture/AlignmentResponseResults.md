# Is the defrost comparison stable across block origins?

**The compact encoding had lower pooled loss at every block origin.** At equal weather weights the counts were 16 lower, 0 tied and 0 higher.

The [plan](AlignmentResponsePlan.md) keeps the same 64 sites on each of eight synthetic tiles and shifts the compression grid. All 512 training nights and both actions enter each origin. The only channel here is the shading normal at a two-second replay step. Loss is squared error in the change from parking to idling with automatic defrost. Differences subtract the full sixteen-map loss from the compact loss.

## Pooled differences by local position

Each cell gives the equal-weight difference in millionths of a squared unit. Columns and rows are local texel coordinates in the compression block. The upper left reproduces the [original comparison](ResponseResults.md).

| Row / column | 0 | 1 | 2 | 3 |
| --- | ---: | ---: | ---: | ---: |
| 0 | -0.137779 | -0.343170 | -0.248315 | -0.242858 |
| 1 | -0.167322 | -0.427452 | -0.469625 | -0.599766 |
| 2 | -0.368815 | -0.627432 | -0.481902 | -0.450308 |
| 3 | -0.346865 | -0.211099 | -0.212594 | -0.100799 |

The largest difference was -0.100799 at (3,3). The mean over origins was -0.339756. The primary decision uses the largest difference, with ties within 10⁻¹² of zero in the unscaled units.

## Changing the weight of rain first

| Rain-first weight | Lower | Tied | Higher |
| --- | ---: | ---: | ---: |
| 0% | 3 | 0 | 13 |
| 30% | 11 | 0 | 5 |
| 50% | 16 | 0 | 0 |
| 100% | 16 | 0 | 0 |

The rain-first weights giving lower loss at all origins form the interval `(0.38531281, 1.00000000]`. For higher loss at all origins the interval is `empty`. Brackets include a boundary and parentheses exclude it. A boundary rounded to eight decimal places can conceal a narrow tie interval. The [detailed table](aligned.txt) gives exact fractions from the exported decimal differences, all tile differences and repair counts.

Origins reuse the same positions and histories. These results describe alignment sensitivity on the existing sample. They do not identify a preferred layout for unseen tiles, real weather frequencies or a visible improvement. The [earlier interaction decision](InteractionResults.md) remains unchanged.

# Terminal differences in stored normals and roughness

The [protocol](JointPlan.md) compares fixed-width labels at each of 16 sites. Each observation uses eight bits per output channel.

| Decoder | Channels | Min labels | Median | Max | Bits × sites |
|---|---|---:|---:|---:|---|
| neural | roughness | 174166 | 959762.0 | 1214305 | 18 bits × 1, 19 bits × 1, 20 bits × 8, 21 bits × 6 |
| neural | normal | 1 | 5161.0 | 18175 | 0 bits × 1, 8 bits × 2, 9 bits × 1, 12 bits × 3, 13 bits × 4, 14 bits × 4, 15 bits × 1 |
| neural | joint | 324874 | 1267078.5 | 1564414 | 19 bits × 1, 20 bits × 5, 21 bits × 10 |
| analytic | roughness | 270526 | 967632.0 | 1215887 | 19 bits × 2, 20 bits × 7, 21 bits × 7 |
| analytic | normal | 1 | 4750.0 | 19893 | 0 bits × 1, 8 bits × 2, 9 bits × 1, 12 bits × 3, 13 bits × 4, 14 bits × 4, 15 bits × 1 |
| analytic | joint | 312494 | 1215100.5 | 1573612 | 19 bits × 2, 20 bits × 4, 21 bits × 10 |

The neural comparison missed the strict majority criterion. The joint width exceeded both separate widths at 5 of 16 neural sites and 3 of 16 analytic sites.

Each row below covers 4,096 values. Near-boundary counts include exact ties. Disagreements compare rounded codes from two implementations of the same shader.

| Decoder | Channel | Near boundary | Ties | Disagreements |
|---|---|---:|---:|---:|
| neural | x | 16 | 16 | 0 |
| neural | y | 16 | 16 | 0 |
| neural | z | 0 | 0 | 0 |
| neural | roughness | 0 | 0 | 0 |
| analytic | x | 16 | 16 | 0 |
| analytic | y | 16 | 16 | 0 |
| analytic | z | 0 | 0 | 0 |
| analytic | roughness | 0 | 0 | 0 |

These counts concern exact differences of stored components at one site. They do not measure normal angles, visible error or game file size.

Run `python contact/joint_score.py` from the repository root.

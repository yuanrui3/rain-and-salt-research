# Preserving ice thickness did not preserve shading

A selective update saved **1,302 of 7,712 active steps** relative to a uniform half-hour limit. It produced the same ice thickness within numerical precision. Yet the packed frost changed in 222 of 656 history and schedule combinations, and the resulting material changed in 218. Counting padded batch updates instead eliminated the entire work saving.

This [retrospective experiment](FrozenSkipPlan.md) uses the [same work definitions](RepairWork.md) and 164 synthetic training pairs. Both new policies fit within twice the hourly baseline under either count. Both improved all five mean contrast errors over that baseline. The uniform policy achieved lower errors than the selective policy for rime, packed frost, roughness and normals.

## What the shortcut guarantees

Each trajectory has five intervals, three earlier weather events and two parts of the shared final event. At the start of each interval the selective policy reads its own signed heat H, the constant heat source a and the interval duration T in hours. It uses an hourly limit if H ≤ 0 and H + aT ≤ 0. Otherwise it uses the uniform half-hour limit. It uses no future events, reference values or information from the other history.

In the [cell model](../transition/cell.py), a step adds a times the elapsed hours to heat. Damping applies only when this sum is positive. The linear path joining two nonpositive endpoints stays nonpositive throughout. Hence every subdivision in a selected interval gives the same ending heat in exact arithmetic. In other intervals the two policies use identical steps. Since rime never enters the heat update, induction gives the same heat at every interval boundary and therefore the same thickness.

Rime still depends on subdivision. For an interval strictly below zero heat with rh < 1, a step of length h multiplies the deviation from the local equilibrium by 1 − rh, where r is the relaxation rate. Two half steps instead multiply it by (1 − rh/2)². The difference r²h²/4 can change the frost sent to the material.

## Measured errors

Each entry is the mean error in the wet-first minus dry-first contrast against the same ten-second unsplit target. Both schedules and all storms receive equal weight. We use absolute error for scalars and Euclidean distance for normals, retaining all 16 sites with fixed target coverage and one neural material. Packed frost is the byte divided by 255.

| Policy | Active steps | Padded steps | Ice (µm) | Rime | Packed frost | Roughness | Normal |
|---|---:|---:|---:|---:|---:|---:|---:|
| Hourly | 4880 | 7216 | 14.750530 | 0.03504667 | 0.01489718 | 0.00592868 | 0.00079887 |
| Half-hour | 7712 | 11808 | 7.333813 | 0.01990959 | 0.00803443 | 0.00320702 | 0.00043041 |
| Selective | 6410 | 11808 | 7.333813 | 0.02791980 | 0.01348637 | 0.00552524 | 0.00074302 |

The largest discrepancies between the half-hour and selective policies on this run were 2.67 × 10⁻¹⁵ in heat coordinates and 2.67 × 10⁻¹⁵ mm in final thickness, rounded up. The maximum thickness contrast difference was below 1.78 × 10⁻¹⁵ mm. We counted a material change if any roughness or normal component changed by more than 10⁻¹².

Active work counts positive steps. Padded work charges all 164 lanes of each order and schedule until the last lane finishes each interval. The latter count assumes no regrouping by cap. Neither includes evaluating the selection rule or shading. These counts cannot establish a runtime advantage or a visible difference. A [follow-up](FrozenProduct.md) retained the discrete relaxation factors, matching all final materials within tolerance on these histories. A constructed counterexample still changed one byte.

The [replay](frozen_skip.py) checks the archived hourly errors. The [independent loop](test_frozen_skip.py) shares the physical rate function, advances each lane separately and checks the decisions, intermediate states, step counts, final frost bytes and contrast reductions.

# Endpoint replay on a fixed grid

The [protocol](Plan.md) asks whether two replays can attain a grid lower bound when the display need not come from a single heat.

The no-repeat condition needs 2,218 records. The packed internal boundaries use 8,868 shared bytes, 236,912 fewer than the single-heat table. Both use two bytes per saved liquid state. This design needs two replays.

The maximum changed coordinates in one record are 82 at −2 °C, 88 at −3 °C, 90 at −4 °C.

| Channel | Air (°C) | Grid radius | Display | Reachable | Single heat | Comparison |
| --- | --- | --- | --- | --- | --- | --- |
| Normal chord | -2 | 0.000250916562 | 0.000250916562 | 0.000501833119 | 0.000501833119 | Below reachable bound |
| Normal chord | -3 | 0.000254959625 | 0.000254959625 | 0.000509919247 | 0.000509919247 | Below reachable bound |
| Normal chord | -4 | 0.000262216746 | 0.000262216746 | 0.000524433487 | 0.000524433487 | Below reachable bound |
| Normal chord | All | 0.000262216746 | 0.000262216746 | 0.000524433487 | 0.000524433487 | Below reachable bound |
| Roughness | -2 | 0.001047460266 | 0.001047460266 | 0.002094920533 | 0.002094920533 | Below reachable bound |
| Roughness | -3 | 0.001074171247 | 0.001074171247 | 0.002148342493 | 0.002148342493 | Below reachable bound |
| Roughness | -4 | 0.001075463782 | 0.001075463782 | 0.002150927563 | 0.002150927563 | Below reachable bound |
| Roughness | All | 0.001075463782 | 0.001075463782 | 0.002150927563 | 0.002150927563 | Below reachable bound |

All takes each maximum separately. Reachable and Single heat are the lower bound and measured error from the [one-heat study](../shading-floor/Results.md). Only a gap above 10⁻¹² counts as strict.

## First maximizing grid witnesses

| Channel | Air (°C) | Branch cut | Time (s) | Site | Lower heat | Higher heat |
| --- | --- | --- | --- | --- | --- | --- |
| Normal chord | -2 | 230 | 7120 | 11 | (221,31) | (221,30) |
| Normal chord | -3 | 241 | 7140 | 14 | (240,55) | (240,54) |
| Normal chord | -4 | 278 | 7150 | 14 | (240,63) | (240,62) |
| Roughness | -2 | 230 | 7120 | 1 | (221,31) | (221,30) |
| Roughness | -3 | 241 | 7140 | 1 | (240,55) | (240,54) |
| Roughness | -4 | 278 | 7150 | 1 | (240,63) | (240,62) |

The last two columns are canonical byte pairs at lower and higher initial heat. Indices begin at zero. These synthetic results do not establish a physical history for new actions, visual detectability or game performance.

# Bounds on registered shading errors

The [protocol](Plan.md) compares three quantities on the same 32-bit grid. Half bounds even unrestricted predictions. Reachable requires a field obtainable at the observation being compared. Table uses one reconstructed heat for all three forecasts. Gap subtracts Reachable from Table.

| Channel | Air (°C) | Half | Reachable | Table | Gap | Decision |
| --- | --- | --- | --- | --- | --- | --- |
| Normal chord | -2 | 0.000250916560 | 0.000501833119 | 0.000501833119 | 0.000000000000 | Agreement |
| Normal chord | -3 | 0.000254959623 | 0.000509919247 | 0.000509919247 | 0.000000000000 | Agreement |
| Normal chord | -4 | 0.000262216744 | 0.000524433487 | 0.000524433487 | 0.000000000000 | Agreement |
| Normal chord | All | 0.000262216744 | 0.000524433487 | 0.000524433487 | 0.000000000000 | Agreement |
| Roughness | -2 | 0.001047460266 | 0.002094920533 | 0.002094920533 | 0.000000000000 | Agreement |
| Roughness | -3 | 0.001074171247 | 0.002148342493 | 0.002148342493 | 0.000000000000 | Agreement |
| Roughness | -4 | 0.001075463782 | 0.002150927563 | 0.002150927563 | 0.000000000000 | Agreement |
| Roughness | All | 0.001075463782 | 0.002150927563 | 0.002150927563 | 0.000000000000 | Agreement |

All takes each maximum separately, then computes the gap. Agreement means the unrounded gap was within 10⁻¹² and is printed as zero. Unresolved means the comparison leaves room between the bounds.

The following temperatures in °C identify the pooled witnesses in the tables below. Exact ties use the first temperature in the order −2, −3, −4 °C.

| Channel | Half | Reachable | Table |
| --- | --- | --- | --- |
| Normal chord | -4 | -4 | -4 |
| Roughness | -4 | -4 | -4 |

## Lower bound witnesses

Each row identifies the first maximizing transition at the specified temperature. A and B are canonical byte pairs on opposite sides, in order of increasing heat. Center minimizes the larger of its two errors over the available pairs. Count gives the number of candidates. The Half bound itself does not require a center.

| Channel | Air (°C) | Bound | Transition | Time (s) | A | B | Center | Count |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Normal chord | -2 | Half | 230 | 7120 | (221,31) | (221,30) | (221,30) | 229 |
| Normal chord | -2 | Reachable | 230 | 7120 | (221,31) | (221,30) | (221,30) | 229 |
| Normal chord | -3 | Half | 241 | 7140 | (240,55) | (240,54) | (240,54) | 215 |
| Normal chord | -3 | Reachable | 241 | 7140 | (240,55) | (240,54) | (240,54) | 215 |
| Normal chord | -4 | Half | 278 | 7150 | (240,63) | (240,62) | (240,62) | 147 |
| Normal chord | -4 | Reachable | 278 | 7150 | (240,63) | (240,62) | (240,62) | 147 |
| Roughness | -2 | Half | 230 | 7120 | (221,31) | (221,30) | (221,30) | 229 |
| Roughness | -2 | Reachable | 230 | 7120 | (221,31) | (221,30) | (221,30) | 229 |
| Roughness | -3 | Half | 241 | 7140 | (240,55) | (240,54) | (240,54) | 215 |
| Roughness | -3 | Reachable | 241 | 7140 | (240,55) | (240,54) | (240,54) | 215 |
| Roughness | -4 | Half | 278 | 7150 | (240,63) | (240,62) | (240,62) | 147 |
| Roughness | -4 | Reachable | 278 | 7150 | (240,63) | (240,62) | (240,62) | 147 |

## Errors attained by the common table

| Channel | Air (°C) | Segment | Time (s) | Site | Reference | Decoded |
| --- | --- | --- | --- | --- | --- | --- |
| Normal chord | -2 | 307 | 7120 | 11 | (221,31) | (221,30) |
| Normal chord | -3 | 327 | 7140 | 14 | (240,55) | (240,54) |
| Normal chord | -4 | 397 | 7150 | 14 | (240,62) | (240,63) |
| Roughness | -2 | 307 | 7120 | 1 | (221,31) | (221,30) |
| Roughness | -3 | 327 | 7140 | 1 | (240,55) | (240,54) |
| Roughness | -4 | 397 | 7150 | 1 | (240,62) | (240,63) |

Indices start at zero. These numerical bounds concern this synthetic field and encoder grid. They do not establish what a player could see.

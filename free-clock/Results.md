# A return at any time during two hours

The [continuous-clock protocol](Plan.md) requires at most one material change between endpoints at every real return time, including the horizon. Individual designs know the future. All uses the same saved record regardless of forecast.

| Air (°C) | Decision | Minimum records | Shared bytes |
| --- | --- | --- | --- |
| -2 | fits | 2,351 | 9,400 |
| -3 | fits | 6,860 | 27,436 |
| -4 | fits | 6,687 | 26,744 |
| All | fits | 8,082 | 32,324 |

The stored liquid code costs two bytes. The size excludes implicit endpoints, code and alignment. A blocked cell rejects this condition. Other decoders may still work.

## Limits on extending a record

| Design | Witness | Air (°C) | Pair | Start index | Rejected index | Time (s) |
| --- | --- | --- | --- | --- | --- | --- |
| -2 | First limit | -2 | 228 | 0 | 409941 | 7000.608158392104 |
| -3 | First limit | -3 | 195 | 0 | 333854 | 4855.290364466192 |
| -4 | First limit | -4 | 204 | 0 | 467022 | 4232.093188760934 |
| All | First limit | -3 | 195 | 0 | 333854 | 4855.290364466192 |

Pair is the zero-based index of the earlier effective event. Time is when the later event first appears at the left endpoint. Indices use a denominator of 2³²−1.

## Largest two-target radii

| Channel | Air (°C) | Radius | Age (s) | Site | Before | After |
| --- | --- | --- | --- | --- | --- | --- |
| Normal chord | -2 | 0.000250916562 | 7110.300056477182 | 11 | (221,30) | (221,31) |
| Normal chord | -3 | 0.000254959625 | 7131.514112174349 | 14 | (240,54) | (240,55) |
| Normal chord | -4 | 0.000262216746 | 7140.259177962090 | 14 | (240,62) | (240,63) |
| Normal chord | All (−4) | 0.000262216746 | 7140.259177962090 | 14 | (240,62) | (240,63) |
| Roughness | -2 | 0.001047460266 | 7110.300056477182 | 1 | (221,30) | (221,31) |
| Roughness | -3 | 0.001074171247 | 7131.514112174349 | 1 | (240,54) | (240,55) |
| Roughness | -4 | 0.001075463782 | 7140.259177962090 | 1 | (240,62) | (240,63) |
| Roughness | All (−4) | 0.001075463782 | 7140.259177962090 | 1 | (240,62) | (240,63) |

The common design attains these pooled radii within the stated budget. Times are rounded. The synthetic display has no guaranteed single physical history for subsequent actions.

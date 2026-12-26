# Material replay after saving initial liquid heat

The [protocol](HeatMaterialPlan.md) uses the first warm hour to label each history. Heat is in millimetres of ice equivalent. The last two columns count unequal input bytes against the corresponding full-state trajectory over 721 observations.

| Levels | First hour | Heat | Index | Decoded | Coverage | Frost |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 45247 | Mild | 0.753963077003 | 34114 | 0.753961588614 | 1 | 0 |
| 45247 | Strong | 0.578691524971 | 26184 | 0.578701350366 | 0 | 0 |
| 256 | Mild | 0.753963077003 | 193 | 0.755859375000 | 96 | 9 |
| 256 | Strong | 0.578691524971 | 148 | 0.580078125000 | 93 | 12 |
| 16 | Mild | 0.753963077003 | 12 | 0.781250000000 | 340 | 124 |
| 16 | Strong | 0.578691524971 | 9 | 0.593750000000 | 402 | 118 |
| 1 | Mild | 0.753963077003 | 0 | 0.500000000000 | 449 | 354 |
| 1 | Strong | 0.578691524971 | 0 | 0.500000000000 | 449 | 334 |

Errors are RMS over sites and time. Changed counts observations with either channel above the site threshold. Normal error uses chord length.

| Levels | Frost | First hour | Normal | Roughness | Changed |
| ---: | --- | --- | ---: | ---: | ---: |
| 45247 | Byte | Mild | 0.000000022479 | 0.000000124258 | 1 |
| 45247 | Byte | Strong | 0.000000000000 | 0.000000000000 | 0 |
| 45247 | Continuous | Mild | 0.000000028286 | 0.000000156385 | 235 |
| 45247 | Continuous | Strong | 0.000000025893 | 0.000000145933 | 328 |
| 256 | Byte | Mild | 0.000011652755 | 0.000065056541 | 92 |
| 256 | Byte | Strong | 0.000017285674 | 0.000097194140 | 88 |
| 256 | Continuous | Mild | 0.000005419904 | 0.000030159844 | 273 |
| 256 | Continuous | Strong | 0.000008191701 | 0.000045840625 | 344 |
| 16 | Byte | Mild | 0.000062168371 | 0.000346251909 | 248 |
| 16 | Byte | Strong | 0.000079103311 | 0.000443484074 | 320 |
| 16 | Continuous | Mild | 0.000059204027 | 0.000329678999 | 273 |
| 16 | Continuous | Strong | 0.000072086833 | 0.000403971597 | 344 |
| 1 | Byte | Mild | 0.001056805404 | 0.005919638159 | 354 |
| 1 | Byte | Strong | 0.000445311776 | 0.002501205900 | 354 |
| 1 | Continuous | Mild | 0.001058648027 | 0.005930127374 | 378 |
| 1 | Continuous | Strong | 0.000445520957 | 0.002502447287 | 378 |

Each ratio divides the larger error by its [shared prediction floor](RestartMaterialResults.md). Decisions use unrounded errors.

| Levels | Frost | Normal ratio | Decision | Roughness ratio | Decision |
| ---: | --- | ---: | --- | ---: | --- |
| 45247 | Byte | 0.000073 | below | 0.000072 | below |
| 45247 | Continuous | 0.000092 | below | 0.000091 | below |
| 256 | Byte | 0.056135 | below | 0.056470 | below |
| 256 | Continuous | 0.026595 | below | 0.026626 | below |
| 16 | Byte | 0.256889 | below | 0.257666 | below |
| 16 | Continuous | 0.234037 | below | 0.234644 | below |
| 1 | Byte | 3.431984 | above | 3.439336 | above |
| 1 | Continuous | 3.437007 | above | 3.444472 | above |

The joint byte-frost criterion at 45,247 levels passed. This is one constructed pair under continuous cooling. It does not test visibility, repeated reloads or performance on other weather histories. Run `python normal-geometry/heat_material_score.py`.

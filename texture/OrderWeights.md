# Why the average defrost result depends on weather order

For two-second shading normals the compact material reduced the mean squared error of the defrost response by **7.93%** relative to sixteen maps. It stored 73,896 instead of 393,600 bytes per tile, a reduction of 81.23%. These percentages concern different quantities. Neither measures the size of a game or a visible difference.

The [planned comparison](ResponseResults.md) gave both weather orders equal weight. The compact method improved the normal response on all eight tiles after rain first and only three after cold first. Its advantage in the first order outweighed its disadvantage in the second. For roughness the mean error fell in both orders.

## Reweighting the same measurements

This is a retrospective calculation using the [saved scores](response.txt). Keep the same nights, tiles, sites, alignment and encodings. Let p be the weight given to rain first. Each order still gets the same weight across tiles. The difference in mean squared response loss is

    compact minus full = p × rain-first difference + (1−p) × cold-first difference.

The differences below use millionths of a squared unit. Counts give the number of tiles on which the compact method lowered loss. The last column gives the rain-first weight at zero pooled difference.

| Seconds | Channel | Rain first | Cold first | Lower after rain | Lower after cold | Equal loss at p |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2 | normal | −0.433066 | +0.157507 | 8 | 3 | 26.6702% |
| 2 | roughness | −0.719161 | −0.256403 | 8 | 5 | none |
| 10 | normal | −0.480187 | +0.220249 | 8 | 2 | 31.4445% |
| 10 | roughness | −0.811269 | −0.164414 | 8 | 5 | none |

For example, at 30% rain first the compact method gives lower pooled normal loss at two seconds and higher loss at ten seconds. At equal weight it gives lower pooled loss at both steps. Each step uses its own replayed states. These weights do not estimate weather frequencies. The ten-second check reuses the same nights.

The zero crossings describe the continuous calculation. Applying the protocol's tie tolerance of 10⁻¹² gives narrow intervals around them. Rounded outwards in percentage points, those intervals lie within 26.6700–26.6704% and 31.4444–31.4447%, respectively. The [check](test_order_weights.py) reconstructs differences from individual method rows, verifies the rounded table and checks decisions on either side.

This sensitivity analysis keeps the [original failed interaction test](InteractionResults.md) and the [equal-weight response decision](ResponsePlan.md) unchanged. It does not test generalization, a perceptual threshold or new weather histories.

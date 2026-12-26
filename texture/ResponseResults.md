# Defrost response within each weather order

**Primary comparison, two-second normals.** Offset had lower mean squared response error.

We used the [response protocol](ResponsePlan.md) on 512 previously inspected synthetic training nights, eight tiles and 64 sites per tile. The full method stores sixteen maps. Offset uses three basis maps with a clear reference. The intervention combines idling with automatic defrost. The ten-second replay reuses the nights. All probes retain the [original corner alignment](OffsetResults.md). No other alignment is measured here.

## Response error by method

A averages squared errors of the predicted action change over both weather orders. The two order columns below are differences in these squared errors, offset minus full. Normals use squared lengths of vector differences. Roughness uses squared scalar differences. Every entry is in the original squared units.

| Step (s) | Channel | Full A | Offset A | ΔA | Δ wet first | Δ cold first |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 2 | normal | 1.73672020e-06 | 1.59894076e-06 | -1.37779435e-07 | -4.33065775e-07 | +1.57506904e-07 |
| 2 | roughness | 2.79399628e-06 | 2.30621446e-06 | -4.87781818e-07 | -7.19160567e-07 | -2.56403069e-07 |
| 10 | normal | 1.80362528e-06 | 1.67365623e-06 | -1.29969042e-07 | -4.80186973e-07 | +2.20248888e-07 |
| 10 | roughness | 2.89713442e-06 | 2.40929280e-06 | -4.87841614e-07 | -8.11268900e-07 | -1.64414327e-07 |

## How the response relates to the interaction

S measures the squared length of the average signed response error across the two orders. I measures the squared length of their difference. The identity ΔA = ΔS + ΔI/4 separates the component hidden by subtracting histories. Tile counts and decisions refer to offset relative to full on A with absolute tolerance 10⁻¹². Column values are rounded after the comparison.

| Step (s) | Channel | ΔS | ΔI/4 | Lower | Tied | Higher | Pooled |
| --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| 2 | normal | -9.04128969e-08 | -4.73665384e-08 | 6 | 0 | 2 | lower |
| 2 | roughness | -2.88586026e-07 | -1.99195792e-07 | 6 | 0 | 2 | lower |
| 10 | normal | -8.29695336e-08 | -4.69995086e-08 | 6 | 0 | 2 | lower |
| 10 | roughness | -2.89166681e-07 | -1.98674933e-07 | 6 | 0 | 2 | lower |

The [original interaction criterion](InteractionResults.md) failed. These [per-tile measurements](response.txt) address a different question that could not be settled from the [previous summaries](../heat-action/ActionBounds.md). This follow-up does not establish behavior on unseen nights, subjective visibility, effects of equal storage budgets or a cause for any difference.

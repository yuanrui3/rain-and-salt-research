# The order advantage survived the material change

On the 121 two-second collisions, saving one weather-order bit lowered the mean joint error by 0.09143 with neural roughness. Even after allowing both forecasts to move against the ordered model by their full measured material differences, the advantage was at least 0.08963. This passes the [primary test](MaterialOrderPlan.md). The ordered forecast improved only 67 of these 121 nights.

Each gain is the frost-only code's error minus the ordered code's error. Each night contributes the larger error across two weather histories. U and O measure how much the material change could move each loss. Subtract both from the analytic gain to obtain the lower bound. The last two columns count nights with a positive bound and a positive measured neural gain respectively, using the specified tolerance.

| Seconds | Nights | Analytic gain | U | O | Lower bound | Neural gain | Guaranteed | Observed |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2 | 121 | 0.091425567 | 0.000708430 | 0.001085816 | 0.089631321 | 0.091431108 | 67 | 67 |
| 2 | 391 | 0.305815001 | 0.001097229 | 0.001356956 | 0.303360816 | 0.305805890 | 341 | 342 |
| 2 | 512 | 0.255148748 | 0.001005345 | 0.001292878 | 0.252850526 | 0.255143100 | 408 | 409 |
| 10 | 121 | 0.108388225 | 0.000742685 | 0.001147568 | 0.106497972 | 0.108394365 | 67 | 69 |
| 10 | 391 | 0.300598207 | 0.001124213 | 0.001369015 | 0.298104979 | 0.300585559 | 341 | 341 |
| 10 | 512 | 0.255173582 | 0.001034047 | 0.001316681 | 0.252822854 | 0.255165374 | 408 | 410 |

Within each replay the rows cover collisions, other nights and all nights. The replays share the same synthetic training histories. The [calculation](material_order.py) checks the [archive](order.txt) and [earlier neural scores](../forecast/results.txt). The [new scores](material_order.txt) use frozen fitted endpoints, analytic targets and one neural material. The budgets require evaluating both materials. They provide no guarantee for unseen histories, different networks, surface normals or visible differences.

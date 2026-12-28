# Three storms require sixteen links

[Plan](WeatherJoinClosePlan.md) · [Counts](weather-join-close.txt) · [Calculation](weather_join_close.py) · [Reverse enumeration](test_weather_join_close.py)

No 15-link assignment works. The minimum is **16 links on three storms**, compared with **14 on four**. Both constructions reverse the sign of the pooled normal drift difference on the inspected sample.

For 15 moves to work on the remaining triple, the priced cost must stay below 15 times the price. Subtracting row and column potentials leaves a nonnegative cost on each edge. We kept only assignments whose remaining cost stayed strictly below the available budget, even when giving one storm the whole budget.

| Storm pair | Edges under the limit | Possible moved counts under that limit |
| --- | ---: | --- |
| 12 | 34 | 4, 6, 8 |
| 31 | 31 | 4, 6, 8 |
| 95 | 25 | 6 |

All surviving counts are even. Their sum cannot be 15. The independent check enumerated completions in reverse row order. Evenness is a result of this particular cost bound. General permutations can move an odd number of sites.

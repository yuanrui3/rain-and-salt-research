# Why 9,000 wrong swaps escaped detection

[Plan](WeatherJoinBlindPlan.md) · [Counts](weather-join-blind.txt) · [Calculation](weather_join_blind.py) · [Endpoint checks](test_weather_join_blind.py)

In the [late-only test](WeatherJoinLate.md), the coarse solver showed zero drift after 9,000 of 19,680 single swaps. The explanation was the reference coverage used in shading.

* In 75 storm pairs the dry-first coverage gate was zero. All 16 sites returned the same base normal and roughness. Every one of the 120 possible swaps per pair passed. The two fitted methods also returned the same base values, so the swaps could not affect either comparison.
* In the other 89 pairs all 16 coarse vectors were distinct. Every nonidentity permutation moved at least one vector and incurred positive squared drift.

The classification agreed for predictions and prediction errors. We checked equality of late dry-first outputs against the zero test on all links, then recomputed both endpoints of every transposition. Because squared terms are nonnegative, any permutation that passes the exact test can only permute equal vectors. Here the fitted outputs are also constant on each such class.

**The check depends on which schedule changes.** If the same sites are mismatched in both schedules, the coarse drift can still cancel even at distinct sites. [Seven swaps across four pairs](WeatherJoinLinks.md) then suffice to reverse the normal comparison. Preserve site IDs across schedules and methods. An unchanged material under zero coverage says nothing about the underlying film or the correctness of those IDs. [Rounded zero](WeatherJoinPrice.md) also requires a separate check.

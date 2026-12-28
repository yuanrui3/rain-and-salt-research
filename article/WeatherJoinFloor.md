# How much precision does the coarse check need?

[Plan](WeatherJoinFloorPlan.md) · [Orders and limits](weather-join-floor.txt) · [Calculation](weather_join_floor.py) · [Checks](test_weather_join_floor.py)

A [late-only error](WeatherJoinLate.md) that reverses a comparison cannot leave both coarse RMS values displaying zero at the original eleven decimal places. We tested two through eleven decimals and treated a value at exactly half a unit as nonzero.

If the reporting threshold is T, each of the two coarse sums of squared distances must be below 2,624 × T². Nonnegativity means that even one link at or above this bound rules out the assignment. We found the first link-cost ceiling permitting a reversal and checked its predecessor. We also replayed the winning assignment and every reversing single swap to find explicit examples that meet both pooled limits.

In the results, E means excluded and P means demonstrated possible. Each string runs from two to eleven decimal places. The entrywise bound alone left two cases open, marked ?. [Charging for pooled drift](WeatherJoinPrice.md) settles those cases.

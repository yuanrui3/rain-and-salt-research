# A fixed mismatch can dilute the result

[Plan](WeatherJoinRatioPlan.md) · [Orders and ratios](weather-join-ratio.txt) · [Calculation](weather_join_ratio.py) · [Independent checks](test_weather_join_ratio.py)

Increasing the interaction penalty raised RMS drift for every fixed assignment we allowed. Correct registration attained the largest percentage increase in each channel. We did not test uniqueness.

| Channel | Smallest increase | Largest increase |
| --- | ---: | ---: |
| Roughness | 15.054% | 16.550% |
| Normal vector | 6.092% | 18.056% |

These percentages compare the higher penalty with the main fit under the same join. A smaller percentage need not mean a smaller error. At the minimizing normal assignment, main drift rose from about 0.000102 to 0.000234. The denominator more than doubled.

We first checked that the main fit’s squared drift stays positive. For a candidate ratio r of squared drifts, we optimized the higher penalty cost minus r times the main cost. A minimum of exactly zero certifies a lower bound on the ratio and a matching assignment. A maximum of zero gives the upper bound. The table converts each ratio to a percentage change in RMS by taking the square root first. These are separate bounds for each channel, with no guarantee that one assignment attains both minima.

[What if site order changes between storms?](WeatherJoinStorm.md)

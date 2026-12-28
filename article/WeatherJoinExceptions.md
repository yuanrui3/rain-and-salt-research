# Three storm pairs suffice

[Plan](WeatherJoinExceptionsPlan.md) · [Subset results](weather-join-exceptions.txt) · [Calculation](weather_join_exceptions.py) · [Checks](test_weather_join_exceptions.py)

With correct site IDs everywhere else, reassigning sites on pairs **12, 31 and 95** reduced the higher penalty’s normal drift below the main fit’s by 4.350%. Roughness drift still increased by 16.233%. Indices start at zero. The example uses unrestricted permutations within each pair, shared across both schedules.

Even allowing the other pairs to use the most favourable single permutation, no two exceptions suffice. The best squared normal drift difference was still positive at about 3.008 × 10⁻¹⁰. For a given exception set we optimized each exception separately and solved one assignment on the sum of the remaining costs. We checked all 12 singles, 66 pairs and 220 triples among the storms able to change this difference. None tied at zero.

These are counts of exceptional storm pairs. [Counting individual wrong links](WeatherJoinLinks.md) gives a different optimum.

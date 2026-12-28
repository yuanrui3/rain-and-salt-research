# A different permutation for each storm can reverse the normal result

[Plan](WeatherJoinStormPlan.md) · [Scores and assignments](weather-join-storm.txt) · [Calculation](weather_join_storm.py) · [Verification](test_weather_join_storm.py)

One [fixed mismatch](WeatherJoin.md) could dilute the reported increase in normal drift but could not reverse it. We now let each of the same 164 synthetic storm pairs use a different permutation of its 16 dry-first sites. Both schedules and every method still share that pair’s assignment.

| Change in RMS drift under the higher penalty | Minimum | Maximum |
| --- | ---: | ---: |
| Roughness | +13.967% | +17.668% |
| Normal vector | −10.145% | +43.662% |

The extrema use different assignments. We optimized the ratio of the pooled sums of squares before converting it to an RMS change. Averaging storm-specific percentages would give a different weighting and can divide by zero.

Only **12 of 164** pairs could change the difference in squared drift through a site permutation. For a ratio, the denominator also changes. The reduced cost at each ratio optimum varied with the assignment for 23 pairs. For each objective the assignment separates by storm once the ratio is fixed. We checked all row and column bounds and replayed the stored assignments on the signed material contrasts. The coarse control remained at zero drift.

This is a worst-case sensitivity check. We know the correct site indices in these data. [How many storms would need a different join?](WeatherJoinExceptions.md)

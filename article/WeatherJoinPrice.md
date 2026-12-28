# A zero display can conceal a reversal at low precision

[Plan](WeatherJoinPricePlan.md) · [Certificates](weather-join-price.txt) · [Calculation](weather_join_price.py) · [Checks](test_weather_join_price.py)

For the [late-only mismatch](WeatherJoinLate.md), the table gives the minimum decimal places needed to rule out a reversed ranking while both coarse RMS values display zero. These are results for this synthetic sample and the two tested channels.

| Score | Channel | First sufficient precision |
| --- | --- | ---: |
| Residual | Roughness | Already impossible without the check |
| Residual | Normal | 5 |
| Raw | Roughness | 3 |
| Raw | Normal | 4 |

For example, four decimals can hide a reversal in residual normal drift. At five decimals it cannot pass the control. The reference was included in that score.

For the two open cases, let G be the summed difference in squared drift and R the coarse roughness sum of squares. A hidden reversal requires G < 0 and R below the allowed sum L. For any positive price p it would follow that G + pR < pL. We minimized the left side on all links surviving the necessary entrywise test. The minimum was at least pL using p = 1/8 for residual normals and p = 1/32 for raw roughness. We checked the assignment bounds on the stored costs and replayed the endpoints.

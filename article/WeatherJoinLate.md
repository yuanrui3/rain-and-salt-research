# What if the site order changes only at the late update?

[Plan](WeatherJoinLatePlan.md) · [Counts and orders](weather-join-late.txt) · [Calculation](weather_join_late.py) · [Checks](test_weather_join_late.py)

The [per-storm example](WeatherJoinStorm.md) used the same wrong order for both schedules. Here we keep the early comparison correct and rearrange only the late dry-first rows. The same mistake affects all methods and the corresponding reference.

With correct IDs, the reference contrast cancels between schedules. A changing join breaks that cancellation. The paper measures drift in prediction errors relative to the reference. We also measured drift directly in the predictions to see what changes if we assume cancellation.

| Score | Channel | Reversals among 19,680 single swaps | Reversal with unrestricted reordering | Reversal if coarse drift stays zero |
| --- | --- | ---: | --- | --- |
| Residual | Roughness | 0 | No | No |
| Residual | Normal | 0 | Yes | No |
| Raw | Roughness | 5 | Yes | No |
| Raw | Normal | 1,171 | Yes | No |

A reversal means that the higher penalty yields lower RMS drift than the main fit. We tested every single swap of two dry-first rows in one storm and separately optimized all 164 permutations together. The two experiments answer different questions.

The coarse solver had zero registered drift. Requiring it to stay at zero excluded every reversal in this late-only test. Even then, 9,000 single swaps passed the check. [All 9,000](WeatherJoinBlind.md) came from pairs with zero dry-first coverage. It is a control for a particular failure, not proof that the sites match. A wrong join shared across both schedules can pass while reversing the normal result.

[Can rounding hide the coarse drift?](WeatherJoinFloor.md)

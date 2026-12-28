# Could a fixed site mismatch reverse the weather result?

[Plan](WeatherJoinPlan.md) · [Assignments](weather-join.txt) · [Calculation](weather_join.py) · [Checks](test_weather_join.py)

**No, under this specific error model.** The [synthetic stamp comparison](../contact/LinkagePhase.md) can change direction when two sites are linked incorrectly. We therefore tested the paper’s weather result directly. We allowed any permutation of the 16 dry-first sites relative to the wet-first sites. The same permutation applied to both schedules, every method and all 164 inspected storm pairs.

For each candidate link we measured how much the wet-first site changed between schedules and subtracted the corresponding change at the dry-first site. We summed the squared lengths over storms, then subtracted the main fit’s cost from the higher interaction penalty fit’s cost. Each assignment selects one entry per row and column. Dividing its sum by 164 × 16 gives the difference in squared RMS drift.

Even the minimum difference was positive, approximately 1.561 × 10⁻⁷ for roughness and 4.078 × 10⁻⁹ for normals. The coarse solver had zero drift under all reported orders. We verified the assignment bounds on the stored costs and recomputed each drift from signed endpoint contrasts.

The size of the increase is [sensitive to the join](WeatherJoinRatio.md). These checks concern a fixed permutation. They do not cover rows that move independently between schedules or changes to the training folds.

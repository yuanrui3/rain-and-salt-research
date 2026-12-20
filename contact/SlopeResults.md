# The slope bound resolves 56 of the 65 remaining comparisons

**Nine comparisons remain open.** Of the 56 additional decisions, 32 involve a zero diameter. One report then identifies the drying history exactly while the other leaves ambiguity. The other 24 compare two positive diameters and use the quantitative slope bound. Both tests gave a strict ordering in 74 cases and agreed in all 74.

[Derivation published before this calculation](https://github.com/yuanrui3/rain-and-salt-research/blob/994a80080334d2389fa666f05f97fdcff042f6a4/contact/RiskSlope.md) · [Original containment results](RiskResults.md) · [Every decision](slope.txt)

## Which report has lower worst-case error?

The target is the stamp's effect on the analytic roughness map at 221 sites on one synthetic film. We allow a predictor to return any vector. We compare the smallest achievable worst-case RMS error for two ways of recording probe readings. Each of the [six ordered comparisons](RiskResults.md) covers 13 nominal positions and four error bounds.

The diameter of a report type is the largest separation of two drying histories that it can make indistinguishable. For this material the magnitude of the derivative at each changing site varies by a factor less than 3/2 along the path. Consequently a positive diameter at least 3/2 times the other implies strictly greater worst-case error. This uses the same rule throughout, including the boundary.

The columns compare the first report with the second. The first two rows preserve all 247 earlier decisions. The last three partition the 65 cases the original rule left open.

| Source | Smaller | Equal | Larger | Open |
|---|---:|---:|---:|---:|
| Both rules | 42 | 0 | 32 | 0 |
| Containment only | 19 | 141 | 13 | 0 |
| One zero diameter | 23 | 0 | 9 | 0 |
| Two positive diameters | 22 | 0 | 2 | 0 |
| Neither | 0 | 0 | 0 | 9 |

## Remaining locations

All nine are at zero reading error with uncertain probe location. Moved allows the probe to shift between the two readings used for a difference. Change uses a fixed unknown position for that difference. Final retains a single final depth at an unknown position.

| Comparison | Error bound | Nominal centres in cm |
|---|---|---|
| Moved versus Change | 0 | 0, 1 |
| Moved versus Final | 0 | −6, −5, −4, −3, −2, −1, 2 |

The two diameters match in each open case. Different intervals of the same length can span different changes in roughness. Allowing motion preserves the possible ambiguities of Change by choosing the same shift twice. It also preserves those of Final by using identical initial readings across the two histories. Thus Moved cannot have lower worst-case error here. Strict worsening versus equality remains unresolved by these rules.

The 303 decisions include 141 ties. They are a property of these measurement assumptions and this analytic path. Counts do not estimate frequencies in nature or establish differences visible to a player.

The [endpoint coverage test](EndpointCover.md) compares the locations of the intervals that each report can hide.

## Reproduce

Run `python -B contact/slope_report.py` from the repository root. Compare the output with [slope.txt](slope.txt). Each case lists error bound, centre, reports, original decision, slope decision and source. A slope decision of unresolved preserves any previous conclusion.

Run `python -B contact/verify_slope.py` for the [independent check](verify_slope.py). It reconstructs all 260 diameters from the recorded pairs of histories and compares integer cross-products. Run `python -B contact/test_slope_report.py` for invented cases and deliberate conflicts and `python -B contact/test_slope_text.py` for both tables.

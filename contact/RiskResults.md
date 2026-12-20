# When a depth reading protects the predicted roughness map

**Saving the change instead of the final depth lowered the best achievable worst-case roughness error at five positions, tied at one and raised it at seven.** This is the primary comparison at an error bound of 1/256 mm per reading. Retaining both depths separately lowered this error relative to the change alone at all 13 positions.

[Derivation and rules fixed before this calculation](https://github.com/yuanrui3/rain-and-salt-research/blob/7751cb97c802eac2e873bcfa9fe34fafb2726eb2/contact/PositionRisk.md) · [Every decision](risk.txt) · [Original depth comparison](PositionResults.md)

We measure the stamp's effect by subtracting the unstamped roughness map from the stamped one at 221 sites. A probe measures average film depth over nine sites and may be displaced one centimetre horizontally. We allow an optimal predictor to return any signed map consistent with its task, even a midpoint that no single drying history produces. We compare its maximum RMS error over the allowed histories, placements and measurement errors.

## Why this follows

The original study measured uncertainty about where drying occurred. A shorter interval of possible histories can still mean a larger change in a nonlinear output. For example, squaring the endpoints of [3/4, 1] gives a gap of 7/16. Squaring the endpoints of [0, 1/2] gives only 1/4.

For this film, each changing coordinate of the signed roughness map moves in one direction along the drying path. The directions can differ between sites. For any report, predicting the midpoint of the two extreme maps achieves half their RMS separation. No prediction can do better on both extremes. The [proof](PositionRisk.md) shows how containment of intervals can therefore establish an ordering without computing the worst-case maps.

At −6 through −2 cm the change helps. At −1 cm both report types can hide the entire path. At 0 through +6 cm the change hurts. These are results at the primary error bound. They concern the analytic material on this one surface. They do not demonstrate a neural model advantage, a change in visibility or a preference among players.

## Limits of the rule

The test resolved **247 of 312 comparisons** across four error bounds. It left 65 unresolved. For example, at +2 cm and the primary bound, the greatest possible separation of histories falls from 74/81 with the final depth to 3/5 with both depths. But the final depth guarantees ambiguity for every interval only up to the width certified here, 3/5. The strict inequality required by the rule fails. Two depths include the final one, so they cannot worsen optimal error. This calculation leaves strict improvement versus equality open.

Each cell counts **smaller / equal / larger / unresolved** worst-case RMS errors for the first report relative to the second. Change is the difference of two readings at a fixed but uncertain position. Levels retains both readings there. Final retains only the second. Moved allows separate shifts when differencing, and Located uses a final reading at a known centre. The bound e is in units of 1/256 mm per reading. These are repeated comparisons on one design, with no sampling interpretation.

| First versus second | e = 0 | e = 1/4 | e = 1 | e = 4 |
|---|---|---|---|---|
| Change versus Final | 0 / 4 / 0 / 9 | 0 / 0 / 6 / 7 | 5 / 1 / 7 / 0 | 0 / 13 / 0 / 0 |
| Levels versus Change | 0 / 9 / 0 / 4 | 13 / 0 / 0 / 0 | 13 / 0 / 0 / 0 | 4 / 9 / 0 / 0 |
| Levels versus Final | 0 / 6 / 0 / 7 | 0 / 6 / 0 / 7 | 6 / 6 / 0 / 1 | 4 / 9 / 0 / 0 |
| Moved versus Change | 0 / 4 / 0 / 9 | 0 / 6 / 7 / 0 | 0 / 8 / 5 / 0 | 0 / 13 / 0 / 0 |
| Moved versus Final | 0 / 4 / 0 / 9 | 0 / 0 / 13 / 0 | 0 / 6 / 7 / 0 | 0 / 13 / 0 / 0 |
| Located versus Final | 0 / 6 / 0 / 7 | 3 / 5 / 0 / 5 | 8 / 5 / 0 / 0 | 5 / 8 / 0 / 0 |

The following nominal centres remain unresolved. Positions are in centimetres.

| Comparison | e | Centres |
|---|---|---|
| Levels versus Final | 1 | 2 |
| Change versus Final | 0 | −6, −5, −4, −3, −2, −1, 0, 1, 2 |
| Levels versus Change | 0 | −1, 0, 1, 2 |
| Levels versus Final | 0 | −6, −5, −4, −3, −2, −1, 2 |
| Moved versus Change | 0 | −6, −5, −4, −3, −2, −1, 0, 1, 2 |
| Moved versus Final | 0 | −6, −5, −4, −3, −2, −1, 0, 1, 2 |
| Located versus Final | 0 | −6, −5, −4, −3, −2, −1, 2 |
| Change versus Final | 1/4 | −6, −5, −4, −3, −2, −1, 2 |
| Levels versus Final | 1/4 | −6, −5, −4, −3, −2, −1, 2 |
| Located versus Final | 1/4 | −6, −5, −4, −3, −2 |

A [separate derivative bound](RiskSlope.md) asks whether the diameters can resolve more cases on this material. The original decisions above stay fixed.

## Reproduction

Run `python -B contact/risk_report.py` from the repository root. Compare with [risk.txt](risk.txt). Each support row gives e, centre, report, largest feasible separation D and guaranteed width w. The subsequent rows give decisions and counts, with unresolved positions last.

Run `python -B contact/verify_risk.py` to [verify all witnesses and recompute widths](verify_risk.py) by elimination. Run `python -B contact/check_risk_material.py` for [1,419 finite difference checks](check_risk_material.py) at 43 changing sites and the original endpoint distance across 221 sites. Run `python -B contact/test_risk_report.py` to check both tables. The derivative proof covers the continuous path. Numerical checks support the implementation.

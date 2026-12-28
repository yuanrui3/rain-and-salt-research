# When does a definite decision become ambiguous?

[Plan](ContactSlewDecisionPlan.md) · [Every boundary](contact-slew-decision.txt) · [Calculation](contact_slew_decision.py) · [Independent interval test](test_contact_slew_decision.py)

Allowing calibration to drift can erase a definite decision even if the recorded contrast never changes. In the all-zero example at residual limit r = 2 µm per channel, both baseline offsets together allow a contrast offset up to 4 µm in magnitude. Independent residuals can add another 4 µm. By second 12 a drift rate s can add up to 11s more before the offset cap. At s = 2/11 µm/s the maximum true magnitude is exactly 10 µm, still quiet. Any higher permitted rate also admits a resolved reading. The all-zero path remains feasible.

Across the same 11 synthetic curves and 11 residual limits, each row below counts 121 conditions. A bracket identifies the last resolved second before the final three quiet seconds. Censoring here means the final three cannot all be quiet.

| Calibration | Speed limit in µm/s | Never | Bracket | Censored | Ambiguous |
| --- | ---: | ---: | ---: | ---: | ---: |
| Continuous | 0 | 3 | 25 | 11 | 82 |
| Continuous | 0.5 | 2 | 16 | 11 | 92 |
| Continuous | 1, 2, 4 or 40 | 0 | 0 | 11 | 110 |
| Reset at 6 | All six limits | 0 | 0 | 11 | 110 |

Of 242 conditions, 192 start ambiguous and 22 stay censored. The other 28 lose uniqueness strictly above their boundaries. One boundary is zero. Nine each are 2/11, 6/11 and 10/11 µm/s. The counts describe invented records, with no estimate of an actual instrument's drift.

## Why equality matters

Using the [offset model](ContactSlew.md), write B = 20 − 2r and E = 2r. At second i after the baseline the largest possible absolute offset is

    Dᵢ = min(B, E + (i − 1)s).

After a free reset Dᵢ = B. The extreme at any given second is attainable by starting at the appropriate baseline endpoint and moving toward the cap. No later true response is constrained. At a reading yᵢ, quiet is guaranteed if |yᵢ| + E + Dᵢ ≤ 10. Resolution is guaranteed if |yᵢ| − E − Dᵢ > 10.

For never, every reading must be guaranteed quiet. For a bracket, the left endpoint must be guaranteed resolved and every later reading guaranteed quiet. Each condition is necessary because a single counterexample defeats the original label. They are jointly sufficient because each holds on every path. For censoring use the [joint final interval test](ContactSlew.md) instead. More permissive speeds retain all earlier possibilities.

A forced bracket can be lost at equality. With r = 0, a single reading of 11 at second 5 and all others zero, s = 1/4 µm/s first permits an offset of 1 at that second. The true contrast may then be exactly 10. The independent check tracks possible last resolved times with unions of intervals, retaining strict and inclusive endpoints.

[Would extra calibration readings help?](ContactSlewAnchor.md)

[Can a physical rate limit make the recorded history impossible?](ContactRate.md)

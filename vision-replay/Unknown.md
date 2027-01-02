# Could a missing label change which forecast wins?

In the [three-frame example](Roster.md), the candidate appears better by 1/32 if we score only the two known labels. Keep both predictions at the unresolved middle frame, 4 seconds. The full mean difference in Brier loss could be **−17/48 or +5/16**. Neither method can claim lower loss from the known labels alone.

This [sensitivity exercise](UnknownPlan.md) hides the label at 4 seconds and deliberately withholds the external event clock. The original fully labeled difference was +5/16. If the glass is independently known to have cleared by 4 seconds, only that completion applies.

For predictions a and b on one frame and a shared binary reference y, the loss difference is (a − b)(a + b − 2y). Keep the known y. For an unknown y take the smaller and larger values over 0 and 1. Average the lower and upper values separately within each component, then give each component equal weight. Both endpoints can be attained because the sensitivity model lets each unknown label vary independently. The interval spans the possible values but intermediate values need not be attainable. With at least one ready slot per component, identical forecasts give exactly zero even if every label is missing.

Weighting matters too. One component with one difference of −1 and another with three differences of +1/2 give −1/4 under equal component weights and +1/8 when pooled.

The [implementation](unknown.py) reports total, ready and known ready slots by component. A component with no ready inputs blocks the target. A component with no known ready labels blocks the known-only score. These bounds concern ready predictions only. They cannot repair missing inputs, establish event membership or replace the censored recovery check. No sampling uncertainty or driving performance was estimated.

Run `python3 -IB test_unknown.py`. The [independent check](test_unknown.py) enumerated shared label assignments for 19,683 synthetic designs with two components. The extrema and known-only scores agreed exactly.

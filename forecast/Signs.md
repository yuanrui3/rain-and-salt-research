# Does the forecast recognize effects in both directions?

This is a post hoc diagnostic of the fixed five-bit forecast. The aggregate errors and the reference split of 486 positive, 22 negative and four unresolved interactions were known before setting this check. We have not examined forecast directions. Do not change the encoders, regression, folds or primary verdict. Reuse only the original training pairs.

For each night, take the response to idling with automatic defrost under rain first and subtract the same response under cold first. Freeze the reference classes using the earlier two-second interaction. Require magnitude strictly above both 1e-12 and the absolute discrepancy with ten seconds. Keep the unresolved group for error calculations.

For the frozen uniform, adaptive and ordered five-bit regressions, and for the exact reading plus order, report predicted positive, negative and zero counts in each reference class. Positive means greater than 1e-12 and negative means below −1e-12. Treat the remaining predictions as zero. Use the same classes for both replays. Pool no scans, coordinates or branches as additional nights.

Report absolute interaction error within each class relative to that replay, and the same error for registered roughness and normal interactions. Verify the weighted scalar average against the published aggregate. Compare sign predictions with an always-positive control by averaging the two resolved classes' correct-sign fractions equally, including predicted zeros as misses. The always-positive control scores one half. Report whether the ordered method strictly exceeds one half at each step. No new acceptance criterion, significance test, population claim or tuning.

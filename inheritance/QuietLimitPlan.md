# Machine arithmetic limit for the delayed frost example

Fix exactly the [quiet-window family](QuietWindow.md), including its two starts, half-hour update, constant heat and multiply order in the packer. Use round-to-nearest binary64 throughout the recurrence, after converting the exact goals and starts once. This follow-up uses the earlier observations at 1–64 and 128, 256 and 512. It is a mathematical audit of the example, with no fresh predictive test.

Before looking at the intervening windows, enumerate K from 1 through 128. Report every exception to the exact trajectory through K + 2, the largest match and the first rounded goal equal to the rounded threshold. Do not assume an initial interval of successes. Check for a constant rounded goal for all K ≥ 128 by enclosing the threshold and goal at 128 strictly inside the same binary64 rounding bin. Check the recurrence to a fixed point for each rounded pair within 160 updates. If either guard fails, leave the infinite tail unresolved.

Independently emulate rounding using integer ratios and parity at midpoints for the conversion, state updates and frost packing. Compare every state and byte up to 160 steps with native arithmetic and compare the observation window with the prior vectorized implementation. Preserve negative results. No extrapolation to other starting states, update schedules, compilers or the engine.

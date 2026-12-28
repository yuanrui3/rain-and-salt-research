# Use the negative control as a check

[Plan](LinkageScreenPlan.md) · [Bounds](linkage-screen.txt) · [Calculation](linkage_screen.py) · [Verification](test_linkage_screen.py)

At two seconds, before contact, add the table and neural methods’ mean normal action errors. Call this diagnostic D. With correct registration it is zero. For a simultaneous reversal at 3, 7 and 8 seconds, D must exceed approximately **99.508 millionths** on this synthetic grid. The [44-row example](LinkageSwap.md) gave 262.558 millionths.

For a link from omitted site i to stamped site j, compare its contribution to the table minus neural gap with the correct link at j. This difference is the gain. Since each stamped row occurs once, the mean gain equals the change in the gap. No allowed link with zero diagnostic cost had positive gain. For all others the gain was bounded above by the cost times the largest observed ratio, about 0.998752. Averaging preserves that inequality. The three-second registered deficit gave the strongest requirement.

This is a necessary condition for these reversals under the tested displacement and depth constraints. Passing the check does not establish that all site IDs are correct. A large D does not establish a reversal. The calculation requires the analytic reference. It is not a threshold calibrated on real imagery.

[What can we check without an analytic reference?](LinkageCode.md)

# A baseline can introduce apparent error after clearance

[Plan](LinkageAnchorPlan.md) · [All controls](linkage-anchor.txt) · [Calculation](linkage_anchor.py) · [Checks](test_linkage_anchor.py)

![44 mismatched rows and their effect on neural normal error before and after clearance](linkage.svg)

Subtracting the two-second residual contrast before scoring prevented a reversal at 3, 7 and 8 seconds. It also introduced new errors. With the [same 44 misplaced rows](LinkageSwap.md), the table’s adjusted normal error exceeded the neural error at 12 and 13 seconds, reversing the registered ordering there.

At three seconds the omitted surface still matches its baseline. Subtracting the signed baseline difference cancels the omitted row entirely, leaving only the true contrast at the stamped site. Every allowed reassignment gives the same average. Once the omitted surface changes, that cancellation need no longer hold.

At 14 and 16 seconds both surfaces were clear. The original errors were exactly zero. Subtraction left the negative of the old mismatch, giving **107.970 millionths** of neural normal error at each time. The adjusted score therefore cannot certify persistence or recovery. Correctly joined rows were unaffected throughout.

A [separate check](LinkageScreen.md) uses the baseline as a warning without modifying the scores.

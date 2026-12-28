# Why a copied state is a useful timing control

Two visits can measure the same state at different times. To test that possibility, use the early endpoint for both visits and let the four lamps follow their prescribed clocks. Simultaneous measurements and matched lamp orders must then give zero drift. A crossed order can still give a nonzero change. The numerical checks below use invented data only.

## A case with a known reversal

Give the five observation times indices 0 through 4. At every lamp and site, let the signed weather response of model A be the time index on the early visit and the index plus one on the late visit. For model B use zero and two regardless of time. Use a zero reference.

| Measurement | A drift | B drift | A drift after copying early to late |
|---|---:|---:|---:|
| Simultaneous at index 2 | 1 | 2 | 0 |
| Same order twice | 1 | 2 | 0 |
| Forward then reverse | √11 | 2 | √10 |
| Reverse then forward | √11 | 2 | √10 |
| Average both directions first | 1 | 2 | 0 |

For forward then reverse, model A's four differences are 5, 3, −1 and −3. Their squares average to 11. Copying the early endpoint removes the constant one and leaves 4, 2, −2 and −4. The mean absolute reference error of A remains 2.5 in every row. This example checks that changing drift need not change the error, even when a ranking reverses.

## What the tests check

- The [analytic case](test_cross_clock_core.py) exercises the decision threshold, the copied-state control, an order reversal and a constant masked site.
- The [path tests](test_cross_clock_paths.py) compare 1,920 synthetic continuations across 96 weather settings with scalar evolution and three-step replay. They also check a melt threshold, relabelings and one impulse at one lamp.
- The [table test](test_cross_clock_report.py) uses eight invented pairs. It rejects incorrect fold, solver schedule, forcing and endpoint assignments and checks that all 48 score rows and 108 comparisons are present.

The [measurement functions](cross_clock_core.py) first form the response to weather order. A separate calculation changes the subtraction order for drift and groups readings by lamp and pair. The [table functions](cross_clock_report.py) check signs using both calculations. They accept arrays from a caller. None of these fixtures runs the [planned comparison](CrossFittedClockPlan.md) or predicts which fitted correction will win.

A [separate table reader](cross_clock_table.py) checks the decimal entries without reusing the scoring code. It verifies signs against the simultaneous comparison, duplicate and missing rows, and the bound on the norm of an average. The [negative controls](test_cross_clock_table.py) introduce ten faults in an invented table.

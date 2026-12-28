# Only one storm switched sides. It did not explain the reversal.

The [full replay comparison](ReferenceCross.md) kept the forecasts fixed. Moving the scoring reference from ten-second steps to two-second steps changed which penalty gave the smaller mean thickness contrast error. Only **pair 49** changed its individual preference, yet the other 163 pairs together were sufficient to reverse the pooled result.

We score absolute error in wet-first minus dry-first thickness at each schedule. The gap is the error at higher weight minus the error at lower weight. Positive favors lower weight. The contributions below average both schedules and divide each group’s total by **all 164 pairs**. Units are µm. Indices start at one in the selected set.

| Pairs | Ten-second target | Two-second target | Change |
|---|---:|---:|---:|
| Pair 49 | +0.000311 | −0.000145 | −0.000456 |
| Other 163 | +0.000973 | −0.000504 | −0.001477 |
| All 164 | +0.001284 | −0.000649 | −0.001933 |

The second row can change sign even though none of its members switched sides. Their margins changed. In total the schedule-specific gap moved by more than 10⁻⁹ mm in one early and three late comparisons. The schedule-averaged gap moved by more than this tolerance in four pairs.

## Replace a target without deleting a storm

Starting at ten seconds, switching just pair 49 left the pooled gap positive at +0.000829 µm. Switching every pair **except** 49 made it negative at −0.000193 µm. No single substitution in this direction reversed the ranking. Starting instead at two seconds, returning just **pair 6** to its ten-second target reversed the ranking. It was the only successful single substitution in that direction. These are scoring checks on known storms. The fitted parameters and all sample weights stayed fixed.

## Which target movements matter?

Let A and B be the lower- and higher-weight predictions for a single contrast at a fixed schedule. At target t the gap is

    g(t) = |B − t| − |A − t|.

Outside the interval joining A and B both errors change at the same rate. Inside it their slopes differ by two in magnitude. If P clips its argument to that interval, this gives

    g(y) − g(x) = 2 sign(A − B) [P(y) − P(x)].

We interpolated all target contrasts together from x at ten seconds to y at two seconds, using x + λ(y − x). The pooled gap had one zero at λ ≈ 0.482543. It lay within the 10⁻⁹ mm decision band for λ from approximately 0.482327 to 0.482759. This is a fraction of a change in scoring targets. It does not imply a simulator step length.

The calculation used exact fractions for the stored binary64 contrast inputs. A separate sweep accumulated slope changes and checked the intervals. The [continuous reference](ReferenceLimit.md) gives a second way to assess the sensitivity.

[Design](ReferenceProjectionPlan.md) · [Computation](reader_projection.py) · [Numbers](reader-projection.txt) · [Checks](test_reader_projection.py)

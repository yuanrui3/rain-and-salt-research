# Which initial heat values change the observed crossing after a reload?

The [grid study](RepeatSaveResults.md) put almost every input at a midpoint of the heat code. This makes Once appear exact on most inputs. Replace the grid by uniform length on the whole initial heat interval [0,1]. This is a geometric sensitivity measure. No frequency in real weather or gameplay follows from this choice.

Retain the [same continuous law, delay, policies and intervals](RepeatSavePlan.md). No fitted parameters. Freeze before evaluating. Define earlier and later as predicted tick below and above the reference tick, respectively. The primary comparison is the fraction of initial heat that moves the first ten-second observation for Repeat versus Once at a ten-second reload interval. Report the signed difference in percentage points even if zero or negative. Report all policies at 10, 60 and 600 seconds, including Clock even though its cooling law is privileged. Also report the fractions moving earlier and later separately, the largest absolute tick shift on positive length, and the supremum of the absolute continuous timing error in seconds. Print fractions and errors to nine decimal places. No sampling uncertainty or significance tests.

## Calculation

Let F(t) = |a| (exp(bt/3600) − 1) / b invert the time to zero heat. Use 65 decimal digits. The heat cells have edges i/45247. Clock cells have edges F(i/10) clipped to the domain, including the final partial cell. Each cell has a single predicted time P to zero heat from the published graph or countdown. Its predicted tick k is ceil((P+D)/10). For heat bounds l and r, intersect [l,r] with [0,1] and use

    A = F(max(0, 10(k−1) − D))
    B = F(max(0, 10k − D))
    late  = max(0, min(r,A) − l)
    early = max(0, r − max(l,B))

The unchanged length is the remainder. Points of equality have zero length. For the extreme reference ticks use the right limit at l and the left limit at r. For continuous error use both endpoint limits by monotonicity. Treat each policy as a step function of the original heat even when it subsequently reloads many times.

## Independent check

Using binary64, independently partition by the full-state observation thresholds. For each reference tick interval, split at all interior code edges. Classify each open piece by a midpoint using the direct vector rollout from the grid audit with independently generated edges. Weight by piece length and check early and late totals against the decimal calculation within 1e−9, maximum shift exactly and timing supremum within 1e−7 seconds. Reject any ambiguity in tick assignment from near-coincident edges unless resolved at higher precision. Check coverage of the full domain and nonnegative lengths. Test invented cells spanning zero, one and several thresholds and boundaries exactly on a threshold before study scoring. Stop on unexplained disagreement. Reuse the original physical assumptions and exclude frozen reloads and weather changes.

Run `python normal-geometry/test_observation_cells.py` for the interval checks.

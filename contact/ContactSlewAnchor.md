# Where could extra calibration readings help?

[Plan](ContactSlewAnchorPlan.md) · [Schedules](contact-slew-anchor.txt) · [Calculation](contact_slew_anchor.py) · [Enumeration](test_contact_slew_anchor.py)

Use the 28 initially definite, noncensored [targets](ContactSlewDecision.md) under continuous calibration at zero drift. Suppose an independent instrument reports zero offset to within ±a µm at selected seconds. Its reading constrains the contrast offset at that second. It changes neither the response nor the instrument. A single common schedule must protect each individually feasible target. We count only extra calibration readings and retain all response observations.

| Calibration | a in µm | Feasible targets | 0.5 µm/s | 1 µm/s | 2 µm/s | 4 µm/s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Continuous | 0 | 28 | 2 | 4 | 4 | 5 |
| Reset at 6 | 0 | 28 | 3 | 4 | 4 | 6 |
| Continuous | 1 or 2 | 27 | 1 | 1 | 2 | 4 |
| Reset at 6 | 1 or 2 | 27 | 1 | 2 | 3 | 5 |

The last four columns give minimum common schedule sizes. Smaller schedules at positive uncertainty cover a smaller target set. The threshold example includes +10 and −10 µm readings at seconds 4 and 5 with r = 0. Any positive uncertainty there permits resolution when drift is allowed, even with a simultaneous calibration reading. Exact zeros at both seconds protect those quiet readings.

## Why the minimum is computable

At a tested second i, a zero observation at t limits the offset magnitude to a + s|t − i| if the two times share a calibration segment. Take the minimum over these limits and the original [baseline and range bounds](ContactSlewDecision.md). This envelope is attainable because its component bounds each change by at most s per second and all are centered at zero. The negative envelope is also feasible.

For each required quiet or resolved sample that fails without extra calibration, at least one chosen time must impose a sufficiently small radius. Eligible integer times form one interval within the segment, respecting strictness for resolution. An empty interval makes the target impossible. Otherwise pool the intervals for the feasible targets and choose the earliest right endpoint. Discard every interval it covers and repeat. Any solution must hit the first interval. Moving that hit to its right endpoint preserves coverage of all intervals previously hit by it, since none ends earlier. This proves minimality by induction.

An independent forward and backward pass checked all 2048 subsets in each setting. The zero readings are stipulated. [What if the instrument reports something else?](ContactSlewRobust.md)

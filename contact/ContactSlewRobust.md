# A zero reading and a true zero are different guarantees

[Plan](ContactSlewRobustPlan.md) · [Schedules](contact-slew-robust.txt) · [Calculation](contact_slew_robust.py) · [Independent check](test_contact_slew_robust.py)

Suppose a calibration instrument has error at most 1 µm. The contrast offset really is zero at second 9. At a drift allowance of 1 µm/s, observing zero then protects 27 of the 28 [targets](ContactSlewAnchor.md) without a reset. Requiring protection for **every possible reading** at the same time leaves 26. Moving the measurement to second 8 restores all 27 feasible targets.

In the all-zero response example at r = 2, a calibration reading of +1 at second 9 permits an observer to infer an offset of +2 there. The alternative path can reach +7 at second 4. A residual of +4 then permits a true contrast of −11 at that second. A zero offset path with zero true contrast also fits the same readings. This defeats a unique never decision.

## A design bound the observer cannot assume

Let a bound the instrument error. For design, suppose the true contrast offset has magnitude at most h at each chosen calibration time. The observer only sees the readings and knows a, the original range, slew and baseline rules. For a guarantee over all realizable readings, replace the radius a in the zero-reading calculation by **h + 2a**.

* Necessity for compatibility follows from the triangle inequality. At each selected time an observer's candidate offset can differ from the generating path by at most 2a.
* Conversely, take any candidate satisfying the enlarged radius. Clip its entire path to [−h,h]. Clipping preserves the baseline, range and slew restrictions, including the optional reset. The clipped path is an admissible generating path. At each calibration time the midpoint of the two offsets is a reading within a of both. True contrasts after baseline can fit the same response observations because they have no other restrictions.

This identifies the union of observer paths across possible readings. A guarantee requires the target on that entire union. The observer does not use h. If h is unrestricted, the candidate itself can generate a matching calibration reading. No schedule can guarantee more than the original uncalibrated decision uniformly over those readings.

For continuous calibration at 1 µm/s with a = 1, the following rows compare the zero-reading schedule at second 9 with a schedule chosen for the uniform guarantee. The minimum covers every feasible target, which can be an empty set.

| Design limit h in µm | Protected at 9 | Feasible | Minimum schedule in seconds |
| --- | ---: | ---: | --- |
| 0 | 26 | 27 | 8 |
| 1 | 26 | 27 | 7, 12 |
| 2 | 18 | 27 | 6, 11 |
| Unrestricted | 0 | 0 | Empty |

We also applied the earlier zero-reading rule at a = 0.5 on the extended grid. Independent enumeration propagated the generating and observing limits separately over all 2048 schedules in each of 128 settings, checking attainable extreme paths. These synthetic comparisons concern identifiability under stipulated errors. They do not establish a calibration requirement for the game or a real sensor.

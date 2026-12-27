# Which four observations belong together?

A fixed-state [view check](Plan.md) requires equal physical state and mask at the same point. Across weather histories, requiring those equalities would remove some of the very changes we want to measure. Conversely, two valid pairs of frames can describe different times of intervention. Subtracting those pairs would confound a change of schedule with a change of action.

This prospective check applies to one stationary surface, one locked camera, one renderer and one declared contrast. It uses invented metadata only. No earlier experiment is rescored.

## Record the comparison before reading outcomes

Choose two physical histories and two distinct lists of numerical update endpoints. Cross them in this order.

| Cell | Physical history | Update schedule |
|---|---|---|
| 1 | A | First |
| 2 | B | First |
| 3 | A | Second |
| 4 | B | Second |

For the signed interaction take (3 − 4) − (1 − 2) on each registered quantity before computing errors. For normals first decode a [common frame](../motion/Frame.md). For a comparison of methods, give each its own locked shader identifier and require identical planned non-shader inputs, sites and weights. Neither method may decide which points are scored. The [two-renderer check](MatchedViews.md) compares corresponding states and tests both packets against a separate reference for visibility.

* **Physical time.** Use exact integer seconds from a common reset for this check. Weather is piecewise constant. Each entry supplies its exclusive end and an immutable forcing identifier. Adjacent identical entries can be split or merged. Actions carry their actual application time and complete event identifier, including parameters. Events at one timestamp retain recorded order and precede integration of the interval starting there. The endpoint excludes events at that instant. No extra observations are allowed during subdivision.
* **Numerical time.** Check the recorded end of every requested update against the declared schedule. One update may consume several weather blocks and actions. Moving a physical event to the nearest update boundary invalidates the comparison. A and B must match their respective declarations in both schedules. Separately inspect that the planned histories differ only in the intended factor.
* **Registration.** Use fixed site IDs and world coordinates and the same build, geometry, stage, illumination, calibration, pose, exposure and surface. Compare each frame with the plan, even if all runs agree with one another. The history identifier excludes numerical scheduling. Endpoint state and film coverage may differ. A missing site record is a packet error. A missing image sample at a recorded site is a visibility gap.

## Keep the boundary cases

Save the four visibility classifications and all four support values for every planned site. The visual interaction requires four registered observations. A film value of zero is a valid observation. For instance, (1, 0, 1, 0) records a persistent contrast in coverage that a rule requiring positive film everywhere would discard. Keep all-zero controls for leakage. Compare raw and masked outputs separately, retaining the authoritative mask and its provenance. Report missing counts and reasons. Do not replace missing image samples by zero, and retain physical evidence when visual coverage is incomplete.

Run `python observability/test_quartet.py` with assertions enabled. The [checker](quartet.py) reuses the [pinhole projection](validate.py). The [fixtures](test_quartet.py) cover all 16 binary support patterns, weather and action contrasts, an equivalent block split, a missing sample, and changes to event order, update times, anchor sets and camera metadata.

This checks declarations. It cannot certify event delivery, independence of mask generation, correct hashes, or actual contact. A production capture still needs [independent contact observations](../contact/Evidence.md), a [continuous-ray visibility check](../ray/README.md), a split manifest and a preset noise tolerance. Subsecond captures require a declared finer clock without rounding events onto this example grid.

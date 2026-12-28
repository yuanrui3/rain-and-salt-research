# The fifth lamp did not raise the threshold on the registered sites

The [band guarantee](RingBox.md) applies to two well-separated roughness ranges. Among the 96 matched comparisons in the [synthetic timing fixture](../acquisition/Plan.md), **all 96 met the tilt condition and none met the opposite-band condition**. We therefore evaluated the actual paired responses directly. Applying the band threshold here would give the wrong impression of the size of the differences.

At each simultaneous observation we compared the reference and neural materials for the same weather history, schedule and 16 fixed UVs. The table gives the smallest independent relative error allowance on both panels that permits every reading to match. Entries are percentages. Adding the vertical lamp to the four ring lamps changed none of these thresholds by more than 10⁻¹¹ in fractional units.

| Updates | History | Fixed gain | Shared across sites | Separate per site |
|---|---|---:|---:|---:|
| One | AB | 0.01822% | 0.01594% | 0.01594% |
| One | BA | 0.05771% | 0.04316% | 0.04210% |
| Four | AB | 0.02102% | 0.01792% | 0.01792% |
| Four | BA | 0.06807% | 0.05071% | 0.04877% |
| Continuous | AB | 0.02181% | 0.01848% | 0.01848% |
| Continuous | BA | 0.07082% | 0.05274% | 0.05054% |

With gains fixed at one, the largest absolute brightness difference divided by the sum of the paired readings sets the threshold. For unknown gain we apply the [component ratio rule](RingTilt.md) once to the whole panel or separately to each site, taking the largest site threshold. Even a separate site gain must be common to its lamps. Allowing that additional freedom lowered the threshold in all three BA comparisons, with no visible change at the precision shown for AB.

The [check](ring_sites.py) also solves the interval intersection by bisection. All sites use an existing training phase. Histories and schedules reuse the same coordinates. No independent sample count or camera accuracy is implied. Equality under bounded error does not measure image quality or how well the model captures the signed weather effect.

[Plan](RingSitesPlan.md) · [Full output](ring-sites.txt)

[Checking each site](RingLocal.md) tests whether the maximum hid smaller changes.

[Distinguishing weather order](RingOrder.md) gives the added lamp a different role on the same signals.

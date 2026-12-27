# A finer target changed some scores but left the same storms in the comparison

With both sides using eight-bit frost, the same five storms qualified across all four conditions at both reference time steps. With continuous frost, the same four qualified. These are the two intersections in the [precision comparison](EncodingMembership.md). **No individual condition gained or lost a qualifying storm.** Qualifying means that thickness drift and error fell while roughness and normal drift and error rose.

The [design](ReferenceMembershipPlan.md) changes only the target used to score predictions. We held fixed the ten-second prefix of each weather history and replayed the common interval at ten or two seconds from those same states. Each replay supplied its own reference ice thickness, frost and coverage for the analytic material. The predictions kept their original inputs, including the ten-second coverage in the reference coverage conditions.

Of 328 histories, one changed frost byte. Neither the coverage byte nor the effective coverage weight changed in any history. At least one component of the analytic shading target changed by more than 10⁻¹² in one history with bytes and 184 histories with continuous frost.

## How often did the direction change?

Each entry counts storm pairs out of 164 for which the higher penalty changed from one category to another when rescored. Categories are lower, tied and higher error, with the original 10⁻⁹ tolerance. Counts apply separately to each of the two prediction coverage sources.

| Frost | Prediction material | Roughness error | Normal error |
|---|---|---:|---:|
| Byte | Neural | 1 | 1 |
| Byte | Analytic | 1 | 1 |
| Continuous | Neural | 1 | 0 |
| Continuous | Analytic | 0 | 1 |

No thickness error direction changed. All three drift labels stayed fixed as required since drift depends only on the predictions. Multiple columns can describe the same storm.

The [replay](reference_membership.py) checks coverage and frost conversion separately and the [scalar check](test_reference_membership.py) looks up inputs by starting states and weather before measuring site residuals. These numerical targets share one solver and prefix. Agreement in membership does not establish convergence or agreement with physical ice.

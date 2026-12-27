# Can two individually valid rendering runs be compared?

Suppose two shaders each render a wet-first history and a dry-first history under two update schedules. Both sets of four frames pass the [individual check](Quartet.md). In the second set, one frame declares a different physical state. The image difference could now reflect the input state, even though the viewing conditions agree. **The shader comparison fails.**

This [prospective check](MatchedViewsPlan.md) addresses a material swap on the same physical inputs. It uses invented metadata. An experiment deliberately changing the state predictor needs a different design.

## What must match?

1. Use one declared plan with two shader roles. Apply the same history, action, camera, illumination, exposure, geometry, site and schedule checks to each role.
2. Match by history, schedule and site identifier. In each corresponding cell compare the state and mask identifiers, position, heat, rime and film, including at sites without a usable image. Physical states may differ across histories and schedules.
3. Compare both sets of visibility classes with a separate reference fixed in advance. A disagreement fails the comparison even if both shaders agree with one another. Never let either method remove a difficult site by changing its own visibility label.

Use the existing plan with the first shader in `locked.shader`. Add `alternate_shader` for the second role and `reference_visibility` keyed by planned site. For each site supply four classes in the order A first schedule, B first schedule, A second schedule, B second schedule. Use `visible` for a registered reading regardless of film amount. For unavailable readings retain the specific reason from the individual reader, including `occluded`, `behind`, `outside`, `other_surface`, `depth_mismatch` or `missing_sample`. A planned gap must match in both packets. An absent site record always fails.

Two conventions matter when reusing the [fixed-state reader](README.md). Its two-frame example includes integration steps in the history identifier. Here we follow the quartet convention. The history identifier covers the physical history, including actions, and the numerical schedule is recorded separately in `updates`. Keep the original execution record for provenance. A schedule-specific digest cannot be substituted for the physical history identifier across both schedules.

A fixed-state test of a material on ice also requires positive film somewhere. The present comparison includes clear controls. Two shaders can have four matched clear readings at a site and still provide no evidence about how they shade ice.

The [reader](matched_views.py) returns `invalid` with a reason for incompatible records. For matched declarations it preserves each site's four statuses and physical film values. The list `common` includes only locations observed in all four cells by both methods. The fields `count`, `full` and `gap` report the number of such sites, whether the entire planned panel was observed and whether any site was incomplete. A matched packet may contain no usable image comparison. A clear reading is still usable. The reader computes no image score and never substitutes zero for a missing sample.

## Checks on constructed records

| Check | Cases | Outcome |
|---|---:|---|
| Film presence crossed with visibility at one site | 256 | 16 complete, 240 incomplete |
| Independent permutations of the two four-frame packets | 576 | Identical reports |
| One altered state or mask identifier, heat, rime or film value | 40 | Each packet valid alone, comparison rejected |
| One altered visibility classification | 32 | Each packet valid alone, comparison rejected |

The first row crosses 16 binary film patterns with 16 visibility patterns. Only the all-visible pattern permits the full interaction, including for an all-clear surface. The last two rows change one of four cells in either role. They exercise five physical fields and four visibility changes. The counts describe test coverage, not failure rates.

Run `python -B observability/test_matched_views.py`. The [tests](test_matched_views.py) also cover wrong roles, registration, event order and update times. An independent scalar calculation derives the expected one-site report directly from the planned cells.

One negative control changes a state identifier in a single frame. With the other shader unchanged the comparison fails. Copying the same invented identifier into the corresponding frame of both shaders restores the original result. Equality alone cannot establish that either frame used the intended state.

The checker compares declarations. For an experiment involving a bounded queue, [check storage separately](StorageControl.md). It cannot verify the provenance of a visibility reference or detect two identical false state records. Camera calibration, scene geometry, actual event delivery and the [spatial and temporal footprint](Sampling.md) still require independent evidence. If any gap remains, preserve the planned denominator and report the missingness before considering a separately labeled [common-site analysis](../article/Readings.md).

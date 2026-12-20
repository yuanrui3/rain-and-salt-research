# Does keeping one earlier survey improve a prediction after several storms?

The [fixed response test](Results.md) used all visits to give a simple rule the best possible fit. Here we ask whether a measurement made before a gap actually helps predict the relief at the end. We compare a fixed change learned from the other two soil textures with two controls. This is a retrospective test on the same published observations. We already know the measured fit bounds and the study authors' description of the trajectories. Publish this design and synthetic tests before calculating the forecast errors. No attempt to reserve these measurements for an independent confirmation.

## One reading, one trajectory

Keep the [corrected archive reader](Identifiers.md) and [selection rules](Plan.md) unchanged. Require three distinct pairs in each of the 45 cells and the original aggregate report. For each texture, preparation and event use the mean of the three distinct reported pairs. This describes the recorded support and equals a tray average only under complete representation. No trajectory links at the tray level.

Hold out one whole texture at a time. For preparation p, let D(t) be the average of the two other texture means at event t under the same preparation. This is a precomputed library of responses to a known laboratory schedule. The library includes both donor textures at the target event. It has no target-texture data. This setup asks about transfer across textures at a known dose history, not real-time prediction of a future storm from concurrent surveys.

For each of the three target textures and three initial preparations, predict visits t = 6, 7, 8. Each follows repeated 20 mm exposures. Write Y(s) for the single retained measurement of the target group at visit s. Compare the following rules.

| Rule | Value used at t |
|---|---|
| Library only | D(t) |
| Keep survey | Y(s) |
| Apply donor change | Y(s) + D(t) − D(s) |

Use s = 4 for the primary comparison. Thus the gap contains two, three or four rain events. The secondary comparison replaces the older measurement with s = t − 1. This gives each survey-based rule one observation in either design. It does not equalize the number of visits needed to obtain fresh measurements over a whole season. Never use a newer measurement to predict an earlier target. Never feed a scored target value back into the older-measurement design.

The change rule composes exactly across unobserved intermediate visits by cancellation of D at those visits. This identity is a property of the rule. It supplies no evidence about prediction error. Use no clipping, including at intermediate states. Count predictions outside the physical ranges H ≥ 0 and T ≥ 1 separately, retaining them in the scores.

## Decisions

Primary endpoint is mean absolute error of height standard deviation in mm. Weight the 27 texture, preparation and target combinations equally. A pooled benefit requires the early survey plus donor change to beat both the library and the early survey alone strictly. Separately require strict improvement against both in every held texture to describe a consistent benefit across textures. Report exact ties and every failure. Repeat descriptively for the area ratio, without combining units.

Report the five distinct rules including the two fresh variants, both pooled and by excluded texture, preparation and gap length. Also report for each channel how often refreshing the survey improves, ties or worsens the change rule. All comparisons use exact fractions before rounding. A texture's different visits and preparations do not represent independent field experiments. Do not attach sampling probabilities or significance tests.

## Checks

* Reproduce the input support and all previously published aggregate discrepancies first. Stop on disagreement.
* Verify donor exclusion by changing every target-texture value except the allowed survey and checking that the corresponding prediction stays fixed. Change unrelated preparations too.
* Recompute direct jumps by accumulating single-event increments. Reconstruct the two-donor prediction as the mean of two separate donor transfers. Check exact equality before rounding. Preserve any range failures.
* Check constant, shared-increment, diverging and physically invalid examples with invented observations, plus inconsistent support and visit order. Run `python -B rainfall-memory/test_updates.py` from the repository root.

A positive comparison could reflect a persistent offset between soil groups. It cannot show that chronological order matters, identify a mechanism, establish generalization to new weather or demonstrate any advantage of learned shading.

# Which defrost errors survive a change of save table?

The [fixed midpoint table](PhaseResults.md) lost 21 within-step order distinctions when the input was rounded to 16 fractional bits. Did those histories already look identical after rounding? For a predictor given only the resulting arrival code and the common inputs, a collision forces one answer for two action responses. Separating many pairs may have little effect if the largest response gaps remain hidden.

## Freeze the inputs

Use only the same 512 training nights, with the two integration steps scored separately. Keep the zero-offset grid with 16 fractional bits and round ties upward. This grid includes 1 and has 65,537 possible readings. It differs from the [original floor bins](README.md). Retain three views of the same arrival readings.

1. **Grid** uses the rounded reading itself. Two orders that collide here must collide in any deterministic scalar recoding.
2. **Fixed** uses the earlier 30 exact midpoint thresholds on that grid, preserving the [previous convention](PhasePlan.md).
3. **Adapted** chooses one nondecreasing table using only rounded arrival readings pooled across both steps. Use the [minimum-cut construction](Separation.md) to separate every pair that Grid can separate. Report the cut indices on the integer grid. Use the earliest upper endpoint and increase the code at equality. Report the actual required levels and bits even if five bits fail. Do not use future values to choose thresholds.

Require the adapted collision sets to equal Grid's exactly at each step. Report changes between steps for all three encodings, out of 1,024 histories. The objective does not optimize that count. Table storage is separate from per-reading bits. Report how many bits a simple list of positive integer cut indices would need using 16 bits for each index minus one, with a known list length.

## Action and shading

Use the [earlier lower bound](README.md) and its information restriction. The predictor knows the solver step and all common inputs but receives no order flag, hidden state or additional observation. The target is the response to 180 seconds of idling with automatic defrost relative to remaining parked. On each collision charge half the distance between the two orders' responses. Divide by 512, counting zeros for separated nights. Use absolute frost and roughness differences and Euclidean distance between changes of normals, averaging the latter two across the same 64 sites on the analytic material. A sum of collision charges bounds the mean response error from below. It is not a forecast of a trained predictor's accuracy.

Split the Fixed bound into collisions already present in Grid and those introduced only by Fixed. Report counts, both contributions and their sum for each step and each target. The primary decision requires at most 31 adapted cuts and a reduction larger than 1e−12 in each of the six bounds compared with Fixed. A tie fails. If five bits cannot represent Adapted, keep the diagnostic and report the budget failure. This is an existence result on known pairs. It does not establish accuracy on new histories or preserve all earlier labels.

## Checks

Verify rounding using exact fractions and an integer quotient. Compare cut count to an independent longest disjoint interval chain. Reproduce the fixed collision and change counts and the earlier floor-bin bounds before interpretation. Check every analytic surface contribution with the independent scalar evaluator and confirm the frost interaction by regrouping the four terms. Require absolute agreement to 1e−12 for unrounded bounds and allow 5.01e−11 for ten-place published controls. Keep the two solver steps separate. Withhold conclusions on any disagreement.

Run `python -B memory/test_recovery.py` on constructed inputs first. Only after publication run `python -B memory/recovery_score.py`.

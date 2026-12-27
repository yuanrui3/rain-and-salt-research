# Does the shading path read the scoring target?

The [earlier runtime control](Boundary.md) followed an invented label change through scalar forecasting. Here test the forecast-to-material interface and the scoring subtraction separately. Use generated inputs only and keep all previous experiments unchanged. Freeze before testing. This checks numerical dependence on the changed inputs, not completeness of a feature declaration.

## Fixed manipulations

Use the original synthetic 512-night generator and four exclusion folds in boundary.py. Work in fresh temporary files with identical forcing and label order. Cover both WeatherFlag and Combined, both neural and lookup materials, and all twelve existing test lamps at the 64 registered sites on the original assignment. Keep the fitted material parameters fixed. Reuse the original forecast routine and lighting path. Check all held nights on each fold, always replacing both orders together.

1. Change only the excluded fold’s post-arrival labels to zero, preserving arrival. On that fold require bitwise equality of the predicted frost arrays and both materials’ predicted lighting interactions. Require the analytic replay interaction to change somewhere and the final absolute errors to change somewhere by more than 10⁻¹⁰ for each method. A change in the score alone is legitimate.
2. Separately set only the excluded fold’s arrival frost to zero. Require the analytic replay interaction to remain identical. WeatherFlag must remain identical, including its shading. Combined is allowed to use arrival. Require at least one change above 10⁻¹⁰ in both its frost and each material’s lighting interaction per fold.
3. As an explicit contamination control, replace predicted frost at the material input with replay frost on the excluded fold in both original and zero-label versions. Verify that the same lighting check now detects a difference for each material on each fold. Never mix the contaminated outputs into the clean score.

Use the original 2-second file interface if supported by the fixture, otherwise its native replay step. State this explicitly. For each fold and arm report the largest differences in forecast, predicted lighting interactions, analytic target and absolute errors. Keep the two fitted materials separate. Validate target and predicted contrasts independently by direct signed sums at both endpoint probes. Reject nonfinite or incomplete comparisons. Record any failed expectation before inspecting variants. No fitted-accuracy claim or new data access.

# Does the calibration decision survive reduction from registered samples?

The [calibration plan](Plan.md) defines the luminance residual on matched patches. The [compound control check](ControlFaults.md) starts with reduced records. Here test the step before those records, including the decision difference between missing a required pixel and having a smaller but complete signal. Use only synthetic scene-linear values in units U = 2⁻¹³. Assume exact registration, no clipping, fixed illumination and common exposure. All other channels keep their original fixture values. No threshold selection.

Use three fitting and three verification groups from the original fixture. For each of two views and two anchors use three pixels. Give each input a unique key comprising group, control kind, view, anchor and pixel. Preserve the expected set independently of input. The two branches share each key. For zero-based patch j in view-major order and pixel p start at (128 + 9j + p)U. The second branch adds the following signed triples in units U.

| j | Return | Positive | Negative |
|---:|---|---|---|
| 0 | 9, −4, −2 | 6, 8, 10 | −7, −4, −7 |
| 1 | −5, −2, −2 | 5, 4, 9 | −9, −8, −7 |
| 2 | 4, 1, 1 | 8, 8, 5 | −9, −10, −8 |
| 3 | 1, 2, −3 | 9, 7, 8 | −8, −7, −6 |

Use half the return differences for locked repeats. Fit multipliers for both null kinds are 1, 1/2 and 3/4. Verification multipliers are 1/2, 1 and 5/4. Verification alone has challenges, with no multiplier. Keep rounding U and challenge size 8U for luminance.

Average registered differences within each patch before taking the maximum absolute null across patches and repeats. Use the smallest positive and largest negative response across required patches. Compare directly to the original calibration rule and joint decision. Also report what changes when taking the maximum absolute pixel residual for nulls only, averaging patches together before taking null magnitudes, or averaging absolute pixel differences within each patch. Retain both control signs. Do not promote an alternative. Include every method even if the decisions coincide.

Check all intermediate quantities with independent rational arithmetic. Reverse and separately permute the two input streams. Exhaustively delete each key once per branch, then duplicate a key by relabelling a sibling pixel within the same patch, keeping row count fixed. Missing data withhold the affected group channel. Reject duplicate or unknown keys and nonfinite present readings. Test simultaneous missing and nonfinite input before reduction. Keep evaluation data out of calibration. No measurement or field incidence claim.

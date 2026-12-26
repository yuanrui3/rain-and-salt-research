# Does the two-replay guarantee survive arbitrary return times?

Freeze before computing a continuous-clock partition or shading bound for the cooling study. Use the [closed endpoint argument](README.md). This is a separate comparison from the [sampled display study](../endpoint-replay/Plan.md). Do not optimize on its measured errors.

## Inputs

One save before learning the future. Liquid heat in [0,1], zero rime, grid q/(2³²−1), right-closed records including zero in the first record, at most 45,247 records. Reuse the three constant cooling laws at −2, −3, −4 °C for 7,200 seconds. Allow every real return time in that interval. Keep the same sixteen registered sites and two evaluators. Freeze canonical labels using the same mask, cap and lexicographically first raw representative per branch, this time over the continuous age domain. Verify equivalence of all raw pairs under each label within 10⁻¹² and check both evaluators.

Form each branch's raw age thresholds using the existing rational enclosures. Activate the new byte at exact equality. Merge only provably simultaneous events. Exclude raw changes with unchanged canonical symbol. Stop for unresolved ordering, an event exactly at the horizon, or any mismatch against independent interior samples. Verify that changing initial heat only translates the age trace by the stated delay under the unchanged cooling forcing.

## Storage comparison

Require at most one canonical change between the two replay endpoints at any real time, even if a shared endpoint belongs to the preceding record. Apply this constraint to the closed span of each record. Report the three individual branch designs and one common design. Start at zero and take the greatest feasible right grid point each time. Check event eligibility and right endpoint floors using rational bounds. Independently verify every accepted interval by checking the event gap condition in delay coordinates. Whenever a right endpoint is below the maximum grid point, verify that increasing it by one grid step violates a specific pair of successive changes in at least one forecast. Retain the first limiting pair, forecast, left grid point, rejected right grid point and horizon witness time. Break ties by forecast magnitude then chronological event order.

Stop each construction after 45,247 records. If incomplete, report a lower bound above budget without claiming a finite minimum. If an elementary cell fails during the scan, report its indices and the responsible pair instead. For a passing design report the exact minimum under the closed endpoint constraint, internal boundary cost 4(N−1) bytes with implicit extrema, and two bytes per liquid save. Do not change the budget or try other grids after a failure. Do not conflate this sufficient condition with the minimum storage necessary for any decoder.

## Shading comparison

Measure the largest transition radius for oriented normals and scalar roughness over sites and canonical changes, independently of the partition. Use the two-target formulas and independent angular and endpoint checks of the sampled protocol. Require finite outputs, unit normals before normalization within 10⁻¹² and agreement between evaluators within 10⁻¹². Check each maximizing transition directly at a positive initial heat strictly inside the first grid cell with its wall time strictly below the horizon. Verify the adjacent symbols at neighboring heats at that same time. Report the first maximizing pair, site and age per forecast and channel. Use chronological order then site to resolve exact ties, then increasing forecast magnitude for pooled maxima. Print channel magnitudes to twelve decimal places.

Only if the common design fits may the pooled radii be called attained with this storage budget. Otherwise report universal lower bounds with attainability unresolved. This is a display criterion. No single-state restoration, gameplay frequency, real-world visibility or engine-speed conclusion.

## Preflight

Run test_windows_all.py, test_grid_windows.py and test_audit_windows.py before scoring. Test oracle agreement on small exact clocks, equality at the horizon and the younger endpoint, inconsistent enclosures, impossible cells and budget exhaustion. Preserve negatives and stop on verification failure.

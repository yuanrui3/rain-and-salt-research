# Can a nonlinear normal grid be averaged before decoding?

The [power-grid results](DriftOrderPower.md) are known at the original 16 registered sites. This retrospective comparison uses the same 33 inspected assignments, both arms, frozen coverage, byte frost, and the registered 4 × 4 site order. Unlike the [bilinear stamp test](../contact/OffsetFilterPlan.md) the target here is the change in weather contrast induced by moving an update. No new fits, images, hardware or holdout claims.

Form disjoint aligned 2 × 2 blocks and a single 4 × 4 block. At each width take the mean of the original three-component normals within each block and normalize it, separately for each history and schedule. Use that binary64 direction as the comparison target. Never average the squared scores first. Report the target ranking against the unfiltered one.

Use the two existing ±1/8 grids at 12 and 16 signed bits per coordinate. Compare three paths for each grid.

* Decode each site with the existing binary32 reconstruction, then average and normalize in binary64.
* Average the signed integer codes in binary64, then apply the inverse coordinate function to the mean code divided by m. For linear coordinates divide by eight. For power coordinates multiply by the absolute value before dividing by eight. Cast the resulting pair to binary32 and reconstruct positive z as in the pointwise test.
* Repeat the second path on exact forward coordinates before quantization, using binary64 throughout including z. This isolates the change of filter representation without integer storage or binary32 arithmetic.

For assignment zero and separately across 1–32 count normal direction changes versus the same filtered target using the original ±10⁻⁹ RMS tie band. Report lost and new nonzero arm-pair occurrences at 10⁻¹² RMS, largest direction vector error and maximum per-pair RMS drift error. Preserve every failure. Check invalid directions and reject rather than clip. Report whether any power-grid advantage in lost occurrences over linear survives averaging the codes and whether it coexists with larger maximum vector error. No interpretation as pixel radiance, perceptual fidelity or measured device filtering.

Check an independent scalar block partition and contrast reduction, reproduce pointwise codes, compare coordinate averaging against a manually derived two-value example and test constant fields. Include a negative control that averages along the wrong axis. Stop interpretation if the checks disagree.

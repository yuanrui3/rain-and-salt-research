# When can a pair of frames test attached ice detail?

Frozen on 18 December before running the fixture. Scope is data quality before a renderer comparison. No imagery, human judgments, training cases or evaluation groups enter. This check can withhold a comparison. Passing it supplies no evidence of improved appearance.

## Unit and invariants

Two synchronized synthetic pinhole views share one fixed physical state and one light. For a material comparison change only the shader variant. For a motion comparison keep the variant and move the camera. The two views must share the same scene build, geometry, signed stage in millimetres, physical and intervention history digest, update time, state digest, surface instance, film mask digest, light digest, intrinsics and locked exposure. These equalities are exact in the fixture. They test within-state comparisons only. Do not apply them across a real storm or a washout.

Use fixed anchor IDs in metres. Per anchor, compare the same world position, physical heat, rime and authoritative film support in both views. Intersect the supplied anchor sets. Record absent IDs separately. Project with the supplied camera and compare only points with actual surface identity and optical-axis depth at the projected sample. Exclude zero support, missing samples, points behind the camera or outside the image, foreground occlusion, depth mismatch and other surface IDs. Report the cause and both denominators. Keep zero support available for leakage diagnostics. Do not use estimated geometry masks as measured samples.

Require at least one common visible supported anchor for a nonempty fixture. This is a usability check, never an adequacy threshold for a study. Fixed tolerances are 10⁻⁶ for rotation orthogonality and determinant, 10⁻⁶ pixel for synthetic coordinates and 10⁻⁶ m for synthetic depth agreement. Real buffers require calibrated tolerances from separate development captures. Missing fields or inconsistent registration invalidate the packet. A well-formed pair without common eligible support is unobservable. Neither condition is a zero-error rendering result.

## Controls

Exercise a matched shader swap and a lateral camera move. Verify known projections independently with analytic points and a rotated camera. Inject mismatches in the stage (38 mm), history, simulation time, exposure, camera, variant, position, physical state, mask and depth, plus an incomplete record, invalid rotation, repeated anchor, nonfinite value, missing visibility and disjoint anchor sets. Check that swapping sides preserves the count. Fail development if any invalid pair is admitted, if occlusion becomes valid evidence or if the known visible correspondence is lost. Report all failures. This is a CPU-only interface check for the [joint protocol](../PROTOCOL.md).

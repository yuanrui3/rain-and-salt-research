# Can these views support a material comparison?

[Design](Plan.md) · [Validator](validate.py) · [Synthetic controls](test_validate.py) · [Report](results.txt)

The three positive fixtures recovered the intended point for a material swap, camera translation and quarter turn. Six well-formed pairs provided no common supported observation. The validator withheld those scores and rejected 23 inconsistent or malformed pairs. The reproduction suite checks all 32 outcomes against the recorded report. These are constructed tests of a measurement interface. No real or rendered observations were evaluated.

The locked-camera example has five anchors on each side. One is visible on ice, one checks for leakage at zero support, one is hidden, one lies behind the camera and one falls outside the image. Changing depth only at the first anchor can leave two apparently matched images without a single usable positive observation. Report such a pair as unobservable, never as zero temporal error.

## Reproduce

From this directory, run `python3 -B test_validate.py | cmp results.txt -`. Assertions must be enabled. The self-contained example in `test_validate.packet()` builds the complete two-frame dictionary. To check the JSON interface from this directory, run

```sh
python3 -B -c 'import json,test_validate as t; print(json.dumps(t.packet()))' | python3 -B validate.py /dev/stdin
```

The command emits JSON. Exit 0 means at least one positive correspondence, 1 means no usable positive support and 2 means invalid input. Counts refer to anchors. They do not estimate the number of independent scenes.

## Required metadata

The outer keys are `mode` (material or motion), `left` and `right`. Each frame contains seven 64-character lowercase hex digests. Compute them upstream over the scene build excluding the compared shader, geometry, ordered history including actions and integration steps, state, authoritative mask, lighting and shader respectively. The validator checks syntax and equality. It cannot authenticate the supplied hashes or prove their sources.

- `surface` identifies a persistent physical instance. `time_s` is the simulation time, `stage_mm` the signed water elevation relative to a common datum, and `exposure_ev` the fixed exposure with `exposure_locked` true.
- `camera` carries [width, height], [fx, fy, cx, cy] in pixels, world centre in metres and three orthonormal, right-handed rows taking world displacements to camera right, down and forward. Use continuous image coordinates with the upper-left border at (0,0). Remove lens distortion and projection jitter first. Integer rounding is outside this synthetic test.
- Each anchor has a unique persistent ID, `xyz_m`, heat in millimetres of ice equivalent, rime and film in [0,1]. Only positive film belongs in the support score. Zero film anchors remain in a separate list for leakage. Positive support alone does not guarantee texture contrast or measurable frost.
- `sample` is explicit null when unavailable or a measured pixel coordinate, optical-axis depth in metres and actual surface ID. A missing key invalidates the packet. Camera range and nonlinear device depth cannot substitute for axial depth. Never fill missing data using the expected projection.

## Limits and next step

This isolates a single fixed state while changing one shader or camera pose. The validator intentionally rejects changes in the underlying weather or state between views. Use it separately within each branch of a time-skip experiment. Before a real capture, establish the coordinate transform, depth conversion, visibility tolerance, stable anchor coverage and minimum detectable contrast using independent development data. The check does not evaluate normal maps, image fidelity, motion blur, timing or physical accuracy.

# O1ak · Which recorded picture would the reviewer see?

January 2, 2027. Design after reviewing the pinned source and before implementing the check. The [original association](Protocol.md) concerns camera messages and model references. The [label join](LabelJoin.md) assumes a trustworthy capture identity for an image. Here we check a necessary intermediate step for an offline reviewer. No video, log, labels, decoder installation or outcome inspection.

## Contract

Use one independently scoped segment per road-camera role. Require the original video asset identity and decoded presentation count, the camera message stream, and the full-resolution encoder index stream. Bind recording, logger segment and road-camera role independently on each side. Supply the expected raw encoder segment from a separate mapping. Never assume it equals the logger segment. Omit cabin, thumbnail, livestream, predictions and reviewer fields.

Build a local comparison from ordered camera rows and encoder indices. Require literal in-range integers, positive ordered exposure clocks and Boolean validity. Refuse duplicate or decreasing camera IDs, exposure starts or ends in the camera stream. Preserve raw index order but use the declared presentation positions, never arrival order. Refuse repeated index identities or positions, mixed segments, wrong camera roles and non-full HEVC. Require increasing frame IDs and exposure clocks in presentation order. Camera IDs need not be consecutive. No interpolation, repair, baseline adjustment or inferred offset.

Report the intersection by frame ID with exact start and end time and both flags valid. Retain counts of camera-only and index-only identities, clock mismatches and invalid flags, counting overlapping reasons. Compare index positions with the zero-based decoded inventory, preserving missing and out-of-range positions. Never compress gaps or infer a different origin. Whole-track consistency requires a nonempty bijection and no failed checks. A camera record or model reference alone cannot establish a video match. No mapping or image is exported. Independent scope and decoded counts are inputs. A matching report cannot prove their authenticity, identify a shared omission or recognize substituted pixels.

## Checks before use

* Start with three camera rows and three matching encoder records at positions 0, 1 and 2. Use nonconsecutive frame IDs and a raw encoder segment different from the logger segment. Permute encoder receipt order. All six permutations must agree.
* At fixed IDs and stream lengths move the middle position to 3 and the last to 4. Expect three matching camera metadata rows, two missing decoded positions and two out-of-range indices. Retain the discrepancy. A nonzero start must also fail.
* Change one exposure by 1 ns. Mark the same index invalid. Expect a clock error and a flag error on one pair. Introduce a missing camera record and a missing index separately, then remove both. The externally established presentation count must still expose the shared gap.
* Check each subset of three camera rows and three encoder records against an independently enumerated membership table with the decoded count fixed. Retain empty cases. Reject a wrong source, camera, segment, asset or codec, repeated positions, reversed presentation identity, malformed types and inconsistent camera clocks. A swapped camera role must fail even when the two roles share all numeric values.
* Keep a negative control for the observation limit. An identically described replacement video is indistinguishable if the asset identity is falsely asserted. Do not interpret the comparison as proof of pixel identity, a runtime failure, a glass label, event timing, or safety.

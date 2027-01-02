# Does the reviewer have the picture the model named?

Suppose three camera messages agree perfectly with three encoder records on frame number, exposure time and validity. The decoded file contains three pictures. If the listed presentation positions are **0, 3 and 4**, only position 0 falls within the file. Two decoded positions lack an index and two index entries point beyond the file. Pairing by row number would silently assign the last two pictures to unverified frames.

This is a synthetic example of an offline review error. The [camera inventory](Inventory.md) can establish the association between model and camera messages. A separate check is needed to connect a camera message to the video used for the [label review](LabelJoin.md).

## Three identities to preserve

The [logging guide](https://docs.comma.ai/concepts/logs/) describes separate road video files and a log of messages for each segment. Use the independently identified full narrow and wide tracks. A reduced copy of the narrow video cannot supply a second camera. The following implementation details apply to openpilot revision `df68acc52d5acbe3cebcd71ff9e20e4064ca56b8`. A recorded segment may use a different version.

1. **Exposure.** Join each camera role on its own frame ID and check both exposure clocks. The [encoder publisher](https://github.com/commaai/openpilot/blob/df68acc52d5acbe3cebcd71ff9e20e4064ca56b8/openpilot/system/loggerd/encoder/encoder.cc#L12-L29) copies this information and assigns distinct counter and segment fields. The [event definitions](https://github.com/commaai/openpilot/blob/df68acc52d5acbe3cebcd71ff9e20e4064ca56b8/openpilot/cereal/log.capnp#L2598-L2605) separate the road-camera indices from other streams.
2. **Segment.** The [logger](https://github.com/commaai/openpilot/blob/df68acc52d5acbe3cebcd71ff9e20e4064ca56b8/openpilot/system/loggerd/loggerd.cc#L124-L147) can subtract a per-encoder starting offset to choose the log segment. The [writer](https://github.com/commaai/openpilot/blob/df68acc52d5acbe3cebcd71ff9e20e4064ca56b8/openpilot/system/loggerd/loggerd.cc#L68-L112) copies the encoder index into the recorded event. Keep the original encoder segment and logger segment separately. Bind them with an independently checked mapping for each stream. A constant offset across a restart is unsafe to assume. Split at discontinuities or withhold that comparison.
3. **Picture.** The [schema](https://github.com/commaai/openpilot/blob/df68acc52d5acbe3cebcd71ff9e20e4064ca56b8/openpilot/cereal/log.capnp#L1179-L1202) distinguishes presentation position, encode order and the encoder counter. The [replay camera](https://github.com/commaai/openpilot/blob/df68acc52d5acbe3cebcd71ff9e20e4064ca56b8/openpilot/tools/replay/camera.cc#L60-L78) requests the picture using `segmentId` and carries `frameId` separately. Confirm the position convention for the actual video and decoder. In particular the logger can discard packets before a keyframe. This source path alone cannot establish that a gap occurred in any recording. Never close a gap by renumbering the remaining indices.

The [replay log reader](https://github.com/commaai/openpilot/blob/df68acc52d5acbe3cebcd71ff9e20e4064ca56b8/openpilot/tools/replay/logreader.cc#L74-L85) can add a frame event for an existing full-resolution index, timed by exposure start when available. Counting both would count one encoded picture twice. The added event time cannot establish when a live predictor received a camera image. Keep this retrospective review separate from the [forecast timing check](Selection.md).

## How to read a result

Use [audit_track](video_index.py) on one road-camera role at a time. It accepts a track specification and three independent inventories. The camera stream contains [Camera](align.py) rows. Each encoder Index contains the original encoder segment, presentation position, camera frame ID, start and end in integer nanoseconds, validity and codec. The Decoded record supplies an independently checked asset tag and a count of pictures in presentation order, excluding headers. Preserve the recording, logger segment and role on every inventory. Use only complete, permitted, independently scoped inputs. This tool does not read video or reconstruct a mapping from a partial recording.

| Invented three-picture example | Matching metadata | Missing positions | Out-of-range positions | Consistent |
|---|---:|---:|---:|---|
| Positions 0, 1, 2 in any receipt order | 3 | 0 | 0 | Yes |
| Positions 0, 3, 4 | 3 | 2 | 2 | No |
| Both streams omit the middle record | 2 | 1 | 0 | No |
| Middle index invalid and end time differs by 1 ns | 2 | 0 | 0 | No |

The [checks](test_video_index.py) agreed with the [plan](VideoPlan.md) for all six permutations and all 64 combinations of camera and index omissions at fixed file length. The last row contributes one flag error and one clock mismatch on the same pair. The consistency flag requires a nonempty one-to-one match. The counting argument uses distinct positions. If every position falls in range and their number equals the file length, none can be missing. No image content enters that argument.

**A passing result has a limit.** A different declared asset failed the check. A deliberately substituted picture represented by a different name but accompanied by the original asset tag and count passed. A shared omission from all three inventories can also escape detection. Confirm provenance and the binding between presented pictures and review receipts independently. Do not filter away failures or alter the acquisition roster.

Run `python3 -IB test_video_index.py` here. No native decoding, video, real labels or model execution was involved. No openpilot failure or driving effect is inferred.

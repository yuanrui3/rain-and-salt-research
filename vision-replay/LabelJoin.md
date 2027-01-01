# A wrong image can carry the right label

In six of eight deliberately mismatched annotation sets, the wrong image had the **same binary label** as the intended image. Checking the label against the event time alone would miss those substitutions. An exact match of the two camera IDs and their timestamps caught all eight in this manufactured replay.

Consider the image at 8.000 s. An obstruction cleared at 6.025 s, so the image is in the first two seconds of recovery. The next image ends at 8.050 s, outside recovery. Both show clear glass in the example. If an evaluator copies the second label onto the first image's key, the resulting table is identical to the correct one. Retaining the original image receipt makes the error detectable before scoring.

## What the check measures

We repeated the [placement test](Placement.md). One model message was delayed at each of 80 positions, separately for each delay below. Each comparison uses five one-second slots. A deliberately faulty annotation selector takes the latest available camera records at the prediction timestamp. The correct selector uses the camera identities referenced by the prediction.

| Delay | Faulty selector still matches | Rejected sets | Of those, labels unchanged |
|---|---:|---:|---:|
| 54 ms | 80 | 0 | 0 |
| 55 ms | 76 | 4 | 3 |
| 56 ms | 76 | 4 | 3 |

All 240 correct sets passed, including reversed row order. At 55 and 56 ms the next frame is available. Only four delayed positions are scored anchors. Substituting the frame at 6 s changes the label. At 5, 7 and 8 s the substitution leaves it unchanged. These are fixed design counts. They give no estimate of annotation error in driving data.

The persistence estimate minus the current estimate had Brier difference −1/5 and no difference in false positives on two recovery samples for every correctly joined set. An annotation mismatch stops evaluation of that set. There is no fallback to the nearest record.

## Using the local evaluator

1. Fix the source, segment and complete [schedule](roster.py) before inspecting labels or outcomes. Feed the three streams to [bind](support.py) using the independent segment end. The [replay](bridge.py) orders tied camera messages before the prediction. Keep the returned keys separate from predictor features.
2. Obtain the annotations independently, blind to scores. Retain each original [Capture](label_join.py) with its source, segment, both frame IDs and both exposure intervals in integer nanoseconds. Pair it with a binary label or an explicit null. Never reconstruct those fields by zipping labels onto replay rows.
3. Call `join(source, keys, annotations)` locally. It checks the complete set before assigning keys. A missing receipt for a presented pair fails the join. An explicit null preserves the slot and can censor recovery. Short input history prevents prediction but still requires a receipt when a pair is present. With no image, the slot stays on the schedule without an annotation.
4. Give the joined references to [evaluate](support.py) alongside the original schedule, replay keys, two forecast sets, independent clearance bracket and observation end. Use the paired exposure interval and prespecified bounds on both camera clocks. The [time checks](support_clock.py) retain unsupported recovery events as censored. The synthetic fixtures assume one transition and no recurrence.

Use `python3 -IB test_label_join.py` for the [end-to-end controls](test_label_join.py). The [plan](LabelJoinPlan.md) includes substitutions on a single camera, wrong sources and segments, changed clocks, duplicate rows, missing evidence and an intentional loss of provenance. [Clock enumeration](test_support_clock.py) checks the interval formulas independently.

This is an evaluation utility for trusted inputs. It cannot establish who produced an annotation, authenticate a recording or detect an erroneous label that carries the expected metadata. No measured windshield visibility, lane accuracy or vehicle performance is reported.

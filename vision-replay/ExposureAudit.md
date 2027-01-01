# Did the exposure already end?

A later camera message can refer to an image whose exposure already ended. A timely message can refer to the wrong frame. An offline evaluator needs both clocks and the recorded frame IDs to distinguish these cases.

## Using the optional diagnostic

For a trusted local full segment in a compatible openpilot environment, confirm the narrow-main and wide-extra camera roles independently. Run from this directory.

```sh
python3 -B audit_segment.py --narrow-main-wide-extra --exposures /path/to/rlog.zst
```

The [reader](audit_segment.py) retains the original inventory and pairing counts. The flag adds an `exposures` object. Each method has one histogram of joint narrow and wide labels. Sum the counts in a method to recover the number of eligible predictions. Never add cameras or methods as if they were separate observations. The reference is the recorded pair after eligibility checks. The four shortcut histograms describe the frames the shortcuts selected, including wrong selections.

For example, this single synthetic row shows why the joint counts matter.

```json
{"narrow": "other/later/ended", "wide": "other/later/open", "count": 1}
```

Both selected IDs differ from the references and both messages came later. At the prediction timestamp the narrow exposure had just ended, while the wide exposure had just started.

| Part | Interpretation |
|---|---|
| matched or other | Whether this camera's selected frame ID matches its recorded reference |
| by or later | Whether the recorded message timestamp is at or before the prediction timestamp, or strictly after it |
| unstarted, open or ended | The exposure has yet to start, has started without ending, or has ended. Equality at the end counts as ended, including a zero-duration exposure. |
| invalid, bad_clock or invalid_clock | Invalid flag alone, impossible time order alone, or both. Retain the recorded timestamp comparison for reconciliation only. No exposure phase is assigned. |
| missing | No candidate on this side. The other side remains visible. The original pair report counts a partial pair only as missing. |

The [implementation](exposure_audit.py) checks every method against the original totals and refuses inconsistent counts. It preserves original row numbers before exclusions. Nearest ties go to the earlier timestamp. The as-of selector can only see messages by the prediction timestamp. It can still select an unrelated or invalid frame. A full-segment check may reject input whose order or IDs are ambiguous. Its result is retrospective and must stay out of predictor inputs.

## Five timelines with one pairing report

In each invented timeline, 1,200 predictions have an initial missing pair followed by 1,199 accepted pairs. Both cameras are synchronized. Relative to the end of the referenced frame, its message is at +5 ms, the next exposure spans +46 to +50 ms, and its message is at +55 ms. Vary only the prediction message time. Both row matching and nearest-message matching select that next frame on both sides for every eligible prediction.

| Prediction delay | Unstarted | Open | Ended | Later message |
|---|---:|---:|---:|---:|
| 45 ms | 1,199 | 0 | 0 | 1,199 |
| 46 ms | 0 | 1,199 | 0 | 1,199 |
| 48 ms | 0 | 1,199 | 0 | 1,199 |
| 50 ms | 0 | 0 | 1,199 | 1,199 |
| 52 ms | 0 | 0 | 1,199 | 1,199 |

The last column overlaps the phase columns. All five original pairing reports agree exactly. The exposure histograms distinguish three cases. These timelines were constructed to demonstrate what the original totals leave unidentified. A completed exposure does not establish that its message was available.

Run `python3 -IB test_exposure_audit.py` for the [controls](test_exposure_audit.py). They include an exhaustive lookup on 192 small clock combinations, explicit ties and missing sides, the five timelines and an injected reader. See the [test plan](ExposureAuditPlan.md). Native reader parity remains unverified. Recorded times do not measure device latency. There are no camera images, glass labels, lane accuracy or driving results in this test.

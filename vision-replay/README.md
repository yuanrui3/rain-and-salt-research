# Evaluating paired cameras and model outputs offline

Start with the [single-log example](Inventory.md) or the [evidence guide](FieldGuide.md). Run `python3 -IB inventory_log.py --example` here for invented inputs without a recording.

The question is whether the data used to evaluate a model were available at the claimed time. The examples use the dual-camera conventions in [openpilot's model publisher](https://github.com/commaai/openpilot/blob/df68acc52d5acbe3cebcd71ff9e20e4064ca56b8/openpilot/selfdrive/modeld/modeld.py#L465-L469) and [message fields](https://github.com/commaai/openpilot/blob/df68acc52d5acbe3cebcd71ff9e20e4064ca56b8/openpilot/selfdrive/modeld/fill_model_msg.py#L79-L87). This work is independent of comma.ai.

* [Association](align.py) matches each road camera ID separately and checks capture times and availability. [Comparison](pairing.py) counts how often ordinal and timestamp shortcuts select a different pair. In the [invented example](test_pairing.py) the first prediction precedes the recorded camera ranges. Both later predictions have valid pairs, yet both ordinal and nearest-message joins select camera messages logged after the prediction timestamp on both occasions. Preserve the missing record and keep the original denominator.
* [Windows](Windows.md) distinguish when each capture occurred from when the prediction was reported. [Clearance](Clearance.md) tests the effect of an uncertain reference event on a paired comparison. These are manufactured examples, not measurements of a vehicle.
* [Exposure audit](ExposureAudit.md) separates recorded frame identity, message time and exposure phase for both cameras. Append `--exposures` to the optional local command below. Five synthetic timelines have identical pairing reports even though the selected exposures can be unstarted, open or ended.
* [Mismatch placement](Placement.md) and [annotation joins](LabelJoin.md) show how a single wrong frame can reverse a comparison, and how to check image receipts before scoring. The synthetic tests below need no recording.
* [Reader agreement](ReaderAgreement.md) checks timing fields separately from event order. [Resampling](Resample.md) distinguishes the time a table describes from the time its inputs become available. In one manufactured case a 40 ms apparent lead disappeared after accounting for those inputs.
* [Grid audit](GridReader.md) optionally compares five conversions on a fixed schedule, preserving missing camera pairs and run boundaries. In the [manufactured trace](GridAudit.md), 43 of 73 ticks have continuous capture support and 28 also have a logged model output from the same run.
* [Hidden causes](Cause.md) can produce identical flags with opposite effects of history. A [second cue](Cue.md) can change a probability estimate while leaving every alarm unchanged. Both studies use invented observations.
* [Two independent reviews](Review.md) preserve glass, glare and blade disagreements. The [recovery test](ReviewScore.md) shows why losing a timestamp can prevent scoring even if losing a label would not. Synthetic controls only.
* [Missing glass labels](Unknown.md) can change which method has lower loss. [Recording identity](Component.md) keeps the two reviews and both forecasts tied to their original components. These examples are synthetic.
* [Decoder checks](Decoder.md) separate field shape, value range and event order.
* [Camera roles](Publisher.md) and [pair selection](Selection.md) affect when an evaluator can identify both inputs. [Recorded anchors](WorldModel.md) can also enter cached representations.
* [Camera coverage](Opportunities.md) retains unreferenced records even if every model message has a valid pair.
* [Video positions](Video.md) link an exposure to a declared picture position and illustrate a substitution that metadata cannot detect.
* [Blinded review cards](Display.md) test whether each answer belongs to the picture pair actually presented.
* [Paired alarms](RecoveryWords.md) preserve decision order and check which clearance events were included.
* Read the [protocol](Protocol.md) before attempting an application. A lane-line probability is not a measure of independent lane accuracy or glass condition. No vehicle control or on-road performance claim is involved.

Run the following checks from this directory using Python's standard library. None downloads data or requires openpilot.

```sh
python3 -IB test_align.py
python3 -IB test_pairing.py
python3 -IB test_segment.py
python3 -IB test_exposure_audit.py
python3 -IB test_bridge.py
python3 -IB slot_time.py
python3 -IB test_support_clock.py
python3 -IB test_support.py
python3 -IB placement.py
python3 -IB test_label_join.py
python3 -IB test_reader_agreement.py
python3 -IB verify_resample.py
python3 -IB test_grid_audit.py
python3 -IB test_grid_reader.py
python3 -IB test_cause.py
python3 -IB test_cue.py
python3 -IB test_review_pair.py
python3 -IB test_review_score.py
python3 -IB test_unknown.py
python3 -IB test_component.py
python3 -IB test_receipt_clock.py
python3 -IB test_anchor_inputs.py
python3 -IB test_anchor_contract.py
python3 -IB test_selection_clock.py
python3 -IB test_opportunities.py
python3 -IB test_inventory_log.py
python3 -IB test_decoder_contract.py
python3 -IB test_video_index.py
python3 -IB test_display_join.py
python3 -IB test_recovery_words.py
python3 -IB test_recovery_batch.py
python3 -IB test_windows.py
python3 -IB test_clearance.py
```

For a trusted local single full rlog, in a compatible openpilot environment, the optional [reader](audit_segment.py) calls [LogReader.from_bytes](https://github.com/commaai/openpilot/blob/df68acc52d5acbe3cebcd71ff9e20e4064ca56b8/openpilot/tools/lib/logreader.py) and prints aggregate alignment counts. It requires independent confirmation that narrow and wide are the main and additional road cameras respectively. Its interface was exercised with an injected reader only. Native parity remains unverified. It does not automatically create study windows or run the driving model.

```sh
python3 -B audit_segment.py --narrow-main-wide-extra /path/to/rlog.zst
```

Do not substitute a decimated qlog or combine recordings with different frame ID origins. A complete full-segment audit may disqualify a recording for scoring. That retrospective status must never enter the causal feature history.

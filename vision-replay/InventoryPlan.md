# O1ai · Walk through a recording without an acquisition schedule

January 2, 2027. Integration plan before writing or running the adapter. Keep the [camera opportunity definitions](OpportunityPlan.md) and the [original protocol](Protocol.md) unchanged. No data acquisition, fitting, native decoding or scoring in this check.

## Intended use

Give a reader with one trusted local full log a way to inspect camera records even if there are zero accepted model outputs. A separate command should use the existing event extractor and coverage code without modifying the original replay command. Require an explicit narrow-main and wide-extra configuration confirmation for local input. Also offer a stand-alone invented example without a reader installation. Mark the source type so example output cannot be mistaken for an observed recording.

Read a nonempty local file as bytes, never as a route identifier. Accept an optional externally supplied SHA256 digest and check it against the exact bytes before decoding. Consume the entire decoder iterator in its original order, including any warning after the last event. A runtime corruption warning, decoder error or structural failure must leave no partial report. Withhold the report if none of the three studied streams appears. Retain single-stream absences, partial matches and zero-model counts when any studied records are present. A successful parse cannot establish file completeness.

Use only a source-local, one-segment namespace. Never build a roster from the available messages. Preserve the two stream panels and original model inventory. The opportunity table must be null. Output aggregate counts only with a fixed input-type tag. Exclude paths, digests, frame numbers, source identifiers, per-message clocks, lane values and labels. A report is descriptive and cannot authorize a replay score.

## Expected controls

Use the [three-pair hand example](Opportunities.md) with invalid unreferenced middle wide record. Expect two accepted model messages out of two, two referenced valid records per camera, one unreferenced valid narrow and one unreferenced invalid wide. Keep all other counts unchanged when the unreferenced wide record becomes valid except its own validity split. Remove both model messages, then remove one camera stream separately. Expect zero accepted pairs in both cases. Preserve references to absent records in the model exclusion counts. Neither absence is proof of a physical camera outage.

Use an injected reader to check exact byte identity and single consumption, digest refusal before decoder access, unsupported or empty input, reversed stream, late warning, and a decoder that raises after a valid prefix. Check both command modes, configuration refusal, absence of output before validation, stability under changing valid lane values and the complete allowlist of aggregate fields. Compare example and injected counts by hand. Do not promote native-reader equivalence from these controls.

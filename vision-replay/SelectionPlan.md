# O1af · When were the chosen frames identifiable?

January 1, 2027. Design before implementation or outcomes. Use the [publisher audit](Publisher.md), [declared input audit](WorldModel.md) and [camera association rules](Protocol.md). This is a development check using manufactured metadata only. No new recordings, learned inference, control interface, pixels or changes to O1.

## Claim under test

A pair of images can already exist in a log at a cutoff even when the information needed to choose that pair is still missing. Test two ways of choosing identical records. A camera-only selector uses a separately declared pair choice with its own availability time. A retrospective selector uses the identifiers in a model message. Count that message among the latter’s required inputs even if the downstream prediction consumes no lane probabilities. Do not infer when a camera-only selector actually chose the pair from a later model match. Missing provenance must fail the check.

## Contract

Use a trusted ordered recipe and an independently supplied actual record of the choices made. A source and segment define one clock and one recording. Each position binds distinct narrow and wide stream tags, camera role, frame ID, start, end, log time and validity. When the selector uses a model message, bind model ordinal, model variant, main and extra IDs, main end, model log time and validity. Require exact role agreement before combining parents. Keep ordered selection separate from the unordered dependency sets in the [graph recipe](ContractPlan.md). A swapped role with equal times and numbers must still be rejected. A manifest cannot authenticate pixels or prove that an unreported operation never occurred.

Retain integer nanoseconds without rounding. For each required camera report future capture if its end exceeds cutoff, late message if only its log exceeds cutoff, or on time otherwise. Report the availability of the selection separately. Include equality. The earliest possible evidence time is the maximum of both camera logs and the selection receipt. Use precisely the original 10 ms absolute start-skew rule. For a model-selected pair also check the existing inventory against the model message’s own time, even if the evaluation cutoff is later. Require increasing clocks and identifiers in each stream within one declared history. Do not label a timing match as complete, uniformly sampled two-second support.

## Frozen cases

Use a 2 s cutoff and two 4 ms exposures ending 5 ms before the cutoff. Base camera logs equal the cutoff. The independent selection record is available at the cutoff. A retrospective selection uses a model message 1 ns later, referencing the same frames. Compare per-view flags, latest time and wait with a hand table, first with matching numeric IDs and then with different IDs. Also test the following.

* Move only the independent selection record forward 1 ns. Delay each camera individually by 1 ns with a fixed externally assigned choice. Move just one capture end to 1 ns after cutoff with its log at that instant. A control that floors the clocks to milliseconds must miss a submillisecond delay.
* On the retrospective arm withhold the message until 55 ms after the cutoff. Separately put a camera message 1 ns after the selecting model message and the evaluation cutoff later than both. The latter is invalid under the original association rule. Test a tied camera message and a model message at the cutoff.
* Reorder the panel of views, exchange distinct stream tags under equal clocks and frame IDs, alter a source, segment, timestamp, frame ID, model ordinal, model variant or selector type, and test unknown provenance. Refuse duplicates, a backwards clock, a missing receipt, a boolean clock or identifier and invalid views. Test an ordered two-pair history with a common target cutoff. Verify a one-nanosecond displacement at large absolute times without floating-point conversion.

Report each case separately. Preserve any discrepancy between the hand check and implementation. The evidence clock is a lower bound on decision time. A detected dependency concerns an offline evaluator and says nothing about how a driving policy actually chose its inputs.

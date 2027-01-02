# O1ag · Camera records outside the model denominator

January 1, 2027. Design before implementation and outcomes. Independent synthetic development check of [O1](Protocol.md). No recording, learned prediction, visibility scoring, inference of missing camera pairs or change to the existing replay gate.

## Question

Would the [model inventory](align.py) notice a failed camera record when no model message refers to it? The inventory checks camera records by following references from model messages. The [grid report](grid_audit.py) follows points and gaps produced on those messages. Neither denominator represents every independently scheduled camera opportunity.

## Two levels of evidence

For a single independently identified full segment with fixed narrow and wide roles, count each stream's recorded rows by validity and whether a model message names that role's ID. Report the model inventory separately, including zero model messages. Do not turn the observed stream lengths, union of IDs, successful matches or nearest timestamps into the number of expected exposures. Missing opportunity counts are unknown without a separate roster.

When available, use a trusted, ordered, independently fixed roster. Bind source and segment, expected main and extra IDs and a positive deadline for each pair. The deadline is for availability of recorded evidence. Verify the roster against the caller's independently supplied source and segment. Require increasing IDs within role and increasing deadlines. Never estimate the roster from the messages being tested. There is no assumption of consecutive IDs or shared numeric IDs across roles.

For each roster row count each view as missing, invalid, future exposure, delayed message or available, in that precedence. Count a camera opportunity only when both views are available and absolute start skew is at most 10 ms. Separately count a model message naming the exact ordered pair, one passing O1 association and one passing by the deadline. Keep the cross-tabulation of camera readiness versus absent, rejected, accepted late and accepted on time. A valid on-time output without camera readiness contradicts the contract. Count additional unscheduled rows separately. No score or rate is defined on an empty support. Compare only aggregate counts. Missing or late distinctions depend on the sealed segment and must stay outside predictors.

Refuse duplicate or reversed keys and malformed types. Refuse stream clock resets. Keep invalid flags and ordered but impossible within-row clocks countable. No output fields carrying source, frame ID, clock, lane values or personal information. No changes to existing command-line defaults.

## Hand checks

Three externally assigned opportunities one second apart. Both cameras at each step finish 5 ms before the deadline and log at the deadline. Main IDs 1, 2, 3 and extra IDs 101, 102, 103. Model records for only the first and third pair, both on time. Expect 2/2 accepted models, 3/3 camera-ready opportunities and 2/3 timely joint observations. Invalidating only the middle wide view should leave all model inventory entries unchanged, reduce camera readiness to 2/3 and move one unreferenced wide record from valid to invalid. Now restore it and remove all model messages. Retain 3/3 camera coverage with zero joint support. Also remove all records with the roster intact.

Repeat without a roster and with a one-opportunity subset. Separately exercise a missing middle camera, a 1 ns camera delay, a capture ending 1 ns after the deadline, a 1 ns model delay, equality and strict excess at 10 ms skew, a model emitted before its referenced camera, an invalid model, an impossible exposure, a mismatched extra ID, and equal numeric IDs across streams. Vary valid lane values. Refuse duplicate IDs, swapped order, changed recording identity, incomplete roster fields, repeated deadlines and boolean identifiers. Verify count conservation in both panels, and check the stream-only result through the existing event extractor using invented records. Preserve discrepancies and the original scorer's refusal when no model pair is eligible.

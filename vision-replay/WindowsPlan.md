# O1c · Causal window preflight, December 31

Manufactured clocks only. These rules implement the timing portion of [O1](Protocol.md) for a narrow main camera and wide extra camera at nominal 20 Hz. No new recordings or outcomes.

## Two clocks

Use integer nanoseconds. Freeze an acquisition origin externally, before inspecting outputs. Starting at that origin, take one slot every second. Commit to the first model frame with narrow end of exposure a at or after the slot and strictly less than 50 ms late. The first capture consumes the slot even on failure. Do not hunt for a valid replacement. Record absent slots explicitly. The proxy decision time d is that message's logMonoTime. Accept only records actually delivered to this constructor in nondecreasing message time, cameras before a tied model. This is an offline proxy. A trustworthy acquisition boundary and a separate availability clock are required for any stronger interpretation.

Process each event once, never consulting the complete recording for uniqueness while emitting. Enforce the O1 identity, validity, skew and timing rules on each matched triplet. A missing or invalid pair clears history. Require adjacent frame IDs on both streams, strictly increasing capture and per-stream message clocks, and consecutive end-of-frame separations in [40,60] ms on both cameras. A gap or model size change resets the run before the next otherwise usable sample. A reversed source clock or duplicate ID terminates that input with an explicit error. Do not reorder to repair. Old emissions stay immutable. A failed source audit disqualifies that segment for later evaluation.

Use the two seconds (a−2 s,a] as input. Require evidence in the same uninterrupted run reaching the left boundary or earlier. A bracketing sample on or before that boundary is for support only. The illustrative feature is elapsed time relative to a and the two inner lane probabilities, with no identifiers, labels or future quality flags. The current-only comparator is the latest arithmetic mean of the two probabilities. No image feature or model fitting yet.

## Separate target path

Only a separate evaluator may see the one-second label. Average both inner probabilities equally over complete valid sample times (a,a+1 s]. Require uninterrupted support through the endpoint, using one bracketing capture if necessary without averaging that extra value. Report a missing label on a gap or censoring. Do not change a previously emitted input because the evaluator lacks support. Report how many target captures end at or before d. These are prospective *outputs* only if their messages postdate d. Never call an entire interval future physical exposure if any such capture overlaps. Do not silently move the target to the message clock. No real comparisons are authorized by this engineering preflight.

## Required checks

Test the exact endpoints, one nanosecond on each side of the cadence and anchor rules, tied availability, missing/invalid/late pairs, a camera already ahead at decision, missing model, changed model size, duplicate or reversed streams, truncated input and output, gap recovery, suffix mutation and an overlapping target. Use a constant closed-form ramp with separate outer lanes, a hand-computed mean, plus an irregular clock crossing the right edge. Require immutable emissions when altering or withholding all later inputs. Report failures before considering a study.

Before the first fixture run, also attempt dropping one interior evaluator point, splicing another manufactured segment with identical clocks after the anchor, and swapping an anchor between segments. Require refusal in each case. These checks concern evaluator identity. They cannot be used to suppress a valid earlier prediction.

### Post-review extension before supplementary checks

Two edge cases were identified in code review after the original manufactured check. A missing pair at the end of a recording must be distinguished from truncation even if no subsequent valid row arrives. Preserve an explicit invalid point on the evaluator path. Additionally report how many averaged target pairs have either start of frame at or before the prediction's message time. This differs from the narrow end count and does not measure individual pixel integration. Test the same regular fixture with a model message 48 ms after its capture and the following camera starting at +46 ms and ending at +50 ms. Add a wide-only crossing. Keep the original target times and values unchanged.

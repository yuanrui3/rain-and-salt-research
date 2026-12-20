# Which region changed first, and which stayed changed first?

Two registered regions can appear in one view without sharing the same history. A surface mark can vanish and return. A patch of visible ice can disappear under a change in lighting. Here we ask two questions about **sampled presence**, with the observation rule fixed in advance.

* Which region was present at an earlier scheduled visit for the first time?
* Which region began its final uninterrupted run of presence at an earlier visit, provided both runs have enough follow-up?

These are properties of a completed sequence of scheduled observations. They cannot establish the exact time of a change between visits, the cause of a disappearance, or persistence past the record. No assumption of monotone growth enters either decision.

## Three constructed examples

Use one bit per region, A then B. A 1 means the measured feature satisfies the specified presence criterion. All rows begin with observed absence in both regions. For the examples below use unit-spaced visits and require at least three terminal observations spanning two ticks. The first visit of that run counts toward the three.

| Feasible observations at successive visits | First presence | Start of qualifying terminal presence |
|---|---|---|
| 00, 10, 01, 11, 11, 11 | A | B |
| 00, 10, unknown, 11, 11, 11 | A | A, B or the same visit |
| 00, either 10 or 01, 11, 11, 11 | A or B | Always the same winner as for first presence |

In the first row A appears at tick 1 and is absent at tick 2. B begins its final run at tick 2 and A at tick 3. In the second row an obscured view could conceal this reversal. Treating the unknown visit as 00 would force both terminal runs to start together.

In the third row, suppose independent evidence establishes that exactly one region meets the criterion but cannot identify which. There are only two possible joint answers, (A, A) and (B, B). Treating the two regions as independently unknown would also permit a tie. Taking all combinations of the two separate order summaries would falsely permit a reversal. Preserve the joint answers.

## Conditions and rule

Keep the planned clock, including missing visits. At each visit specify a nonempty subset of 00, 01, 10 and 11. Completely missing evidence permits all four. A narrower set needs independent justification. The baseline must certify 00. Use integer ticks from zero and one common schedule for both regions. The input sets may vary freely across visits. If calibration uncertainty couples several visits, apply the calculation conditional on each feasible calibration and combine the resulting sets. The unrestricted calculation alone can then be too permissive.

Use the [single-region follow-up rule](../contact/Intervals.md) on absence to define a qualifying run of presence. The default minimum span is two ticks. A larger span must be set before observing outcomes. Report a time order only when both regions qualify. Otherwise retain which region, if any, qualifies. A tie means the same sampled visit. Do not translate it into simultaneous physical change. Keep an answer only if a single completion of the observations produces both parts of it.

## Why the scan is exact

The [implementation](order.py) keeps a set of states. Each remembers which regions have appeared, their first order, which can still qualify and the relative order of the latest absences. It branches over each feasible pair of bits at the current visit and merges identical states.

First presence is settled at the first nonzero pair, subject to checking whether the other region ever appears. Terminal presence begins immediately after the most recent absence. With 10, B is absent now and A was last absent earlier. With 01 the order reverses. With 00 the absences coincide and with 11 their ordering does not change.

For a terminal run to qualify it must include every visit from a common cutoff onward. The cutoff is the earlier of the third-to-last visit and the last visit at least the required span before the end. If either visit does not exist, neither region can qualify. A zero at or after the cutoff disqualifies that region. These updates use only the retained state and the current pair, so merging identical states cannot lose a feasible continuation or introduce a new one. The state count is bounded independently of the number of visits.

Run `python -B observability/test_order.py` for [direct enumeration](test_order.py) of all 3,375 combinations of three uncertain visits under each of two follow-up schedules, 250 additional constructed clocks and 128 checks against the contact rule. These are software checks. No photographs were classified. The [Lake Tarfala description](Tarfala.md) alone cannot supply the required per-visit evidence.

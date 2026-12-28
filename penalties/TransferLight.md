# A one-level ambiguity can change a highlight for one minute

Two states in family 5 give the same packed normals and roughness for the analytic material at every registered site and sampled minute. Switch to the learned material. At minute 23, centre 2, the packed normals still agree but the roughness bytes are 25 and 26. Under an overhead light the two linear specular responses are **19.39415 and 17.84937**. The same old identity cannot predict both.

The example connects two different requirements for a saved state. The [lowest-rime restart](PatchRadius.md) stays within one level per target component. That guarantee does not translate into one response unit. The diagnostic uses [unit directional lighting](PatchLightPlan.md) and a fixed view along the surface vertical. A linear specular peak can exceed one. We have no camera exposure, tone mapping, background or threshold for visibility.

## What is lost when the material changes?

We held the phase-100 geometry, sampled weather and registered centres fixed. An old joint identity specifies all four component bytes over 16 centres and 184 minutes, within one known family. Each [ambiguous identity](PatchSuffix.md) has exactly two possible target sequences. For each of those identities, both candidates were shaded with the **same target material**. We compared all 33 directional lights at every site and minute.

| Old material | Ambiguous / total classes | Largest light gap | Best worst error with free outputs | Minute | Centre |
|---|---:|---:|---:|---:|---:|
| Analytic | 23 / 47,628 | 1.544781 | 0.772390 | 23 | 2 |
| Learned | 11 / 47,640 | 1.543714 | 0.771857 | 21 | 12 |

Both maxima occurred in family 5 under the overhead light. The reverse example used roughness 24 and 25. Each ambiguous class gave a positive separation. All other classes had exactly one target sequence. These counts weight old identities once within a family and do not estimate gameplay frequencies.

For a class with two possible outputs, choosing either complete target sequence risks the full maximum gap. Predicting their coordinatewise midpoint halves the worst error. The triangle inequality proves no single prediction can do better. The midpoint need not come from an admissible state.

## Why the sample clock matters

A packet contains 33 lamp readings at each centre. For each of 152 possible start minutes, we took every reading at the middle minute, or sampled one direction per minute for 33 minutes in forward or reverse order. The state evolves identically under all three queries. A hit means that at least one reading separates the two target sequences by more than 10⁻¹⁰.

| Old material | Ambiguous class and start combinations | Simultaneous hits | Forward hits | Reverse hits |
|---|---:|---:|---:|---:|
| Analytic | 3,496 | 22 | 654 | 654 |
| Learned | 1,672 | 10 | 292 | 292 |

Why such different counts? **Each ambiguous class differed at just one sampled minute.** At that minute every direction separated the alternatives at some site. For a changed minute m, a sweep starting at s therefore hits exactly when m−32 ≤ s ≤ m and 1 ≤ s ≤ 152. The simultaneous packet requires s = m−16. Minutes 12 and 9 in family 8 were too early ever to be a packet centre. Repeating only the overhead lamp across the window reproduced the sweep hit sets. Repeating it at the centre reproduced the simultaneous sets.

Forward and reverse order hit precisely the same cases but sometimes gave different gaps. For analytic old identities the two peak gaps were 1.544781 and 1.339674 respectively. The window determines whether the ambiguity is sampled here. Direction affects the measured size. The sweep answers a different question from a snapshot, so these counts cannot establish that it gives a more accurate image.

Can we choose the minutes before the visit? With eight readings, [the preferred schedule changed](TransferSchedule.md) when we left each storm pair out of the selection step. Different tie choices could reverse the comparison again.

## Reproduction

* [Light plan](TransferLightPlan.md), [calculation](transfer_light.py), [scalar check](test_transfer_light.py) and [results](transfer-light.txt). Peak rows list family, two sweep indices, minute, centre, lamp, gap and half gap. Target rows give three normal bytes, roughness and response. Only minutes are one-based.
* [Timing plan](TransferTimingPlan.md), [calculation](transfer_timing.py), [inverse clock check](test_transfer_timing.py) and [results](transfer-timing.txt). Each schedule row lists hits, distinct classes hit, peak gap, additions and losses against simultaneous, then minimum and maximum hits per start.
* [Window control plan](TransferSupportPlan.md), [calculation](transfer_support.py), [independent check](test_transfer_support.py) and [class records](transfer-support.txt). Each class row lists the old material, family, sweep rows, changed minutes, separating lamp counts, single-minute full-support flag, overhead window and centre hits, then disagreements with forward, reverse and simultaneous. Peak rows list maximum hits and the starts attaining that maximum.

All three analyses are exploratory. We used the original [synthetic rime sweep](PatchFill.md). No new weather groups or fitted corrections entered these tests.

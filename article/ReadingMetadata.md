# What does the decoder get for free?

Two nearly identical pictures can tell different stories about a time skip. Before asking a model to infer what happened, specify what the decoder learns about the light and the clock. Two synthetic examples show how much the answer can change even when the saved scene stays the same.

## A synthetic frost panel

A cold humid spell and a warmer dry spell occur in one order or the other. Six panels per history represent different update schedules and material sources. Each panel contains linear readings from 16 matching surface locations under four lights. A second design adds a light directly overhead. Each reading has 1% error allowance before rounding to eight bits.

A single gain applies across the entire panel. Suppose the same metadata could describe two gains whose larger-to-smaller ratio is at most 1.005. If any opposing candidates can yield the same codes, no decoder given those codes and that metadata can always choose the right order.

![On both designs 14 of 16 surfaces separate at exact gain, six at ratio 1.005 and zero at 1.01. At unrestricted gain within the tested range the fifth lamp removes 171 ambiguous pairs.](metadata.svg)

Across the [16 synthetic surfaces](../staf/RingPhase.md), exact gain information leaves **14 surfaces** with no ambiguity. At a ratio limit of 1.005 that falls to **six**. At 1.01 all 16 admit at least one ambiguous pair. The vertical lamp changes none of those counts. But when each explanation can use any gain from 0.95 to 1.05, the additional lamp eliminates **171 of 566** ambiguous pairs. Many alternatives disappear while the most confusable alternative survives.

In an evaluation, report both counts. Also distinguish measured calibration from giving a decoder the true gain. On the first surface, adding [two reference patches](../staf/RingReference.md) left 28 of 36 four-light pairs ambiguous. Giving the exact gain removed all 36.

## Can a decoder waste a useful reading?

In the preceding comparison, equal gain means that the two explanations must agree on its value. A match at **any** shared gain from 0.95 to 1.05 counts against separation. Now fix that value at exactly one. All 16 surfaces separate. Every observation consistent with one history is impossible for the other.

Consider a decoder that compares readings against nominal templates and chooses the closest by maximum code difference. With reference templates on reference panels it can return the wrong order on **20 of 96 panels** under five lights. On one surface, the overhead reading at site 5 rounds from 203.524 to 204. Reducing the linear signal by 1% gives 201.489, rounded to 201. That [single change](../staf/RingSparse.md) sends the decoder to the wrong order.

A [different rule](../staf/RingBoxDecode.md) compares observations with the range of codes each template can produce under the specified error model. This resolves every panel when the material matches. When the template uses the other material, 24 of 96 reference panels can still tie under five lights. A fair test should state what the decoder knows about the material and count ties separately.

## A save before a heat pulse

The [pond example](PulseTiming.md) asks whether a pulse will melt the last ice and reset the rime. The encoder stores which of 88 equal intervals contains the melt threshold. The pulse time is chosen later. The two possible outcomes disagree at 351 of 541 timestamps. Assume independent uniform times within the tested two milliseconds.

With a clock spacing of 1/176 of that interval, the mean count of wrong timestamps changes from **351/352 to 1,755/1,408** when every clock boundary moves half a spacing and the two ends are clipped. The shifted clock even has one extra bin. Its boundaries miss all the save-cell midpoints where the optimal decisions change.

The decoder knows the shift. It can still lose information inside a bin. Report the [existing save](../heat-action/PulseFixed.md) and the [clock alignment](../heat-action/PulseOffset.md) alongside the number of bins. A save optimized separately for every clock answers a different design question.

## How many bits describe the shift?

For an independent uniform offset, call a spacing acceptable if the mean stays at or below one wrong timestamp. With **six offset bits**, 64 equal labels preserve that decision at every spacing in the study. Preserving the exact mean instead requires a multiple of 176 equal labels. Both 176 and 256 labels fit in eight bits, but only the 176-label partition preserves the mean everywhere. The [boundary calculation](../heat-action/PulsePhaseBits.md) explains why. This counts only the shift label and leaves the saved state and the action bin unchanged.

## How to interpret these examples

The lighting test asks about the existence of a collision. The clock test averages mistakes under a distribution. Neither measures the fraction of players who would notice a change. Both use previously inspected synthetic examples. No scene was recaptured for these comparisons.

[Gain decisions](../staf/RingRatio.md) · [First ambiguous pair](../staf/RingCut.md) · [Numerical checks and figure](metadata_figure.py)

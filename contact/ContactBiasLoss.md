# A missing final reading can conceal a return

A synthetic hit leaves an 80 µm difference through second 8 and no difference afterward. With a stable calibration offset, exact residuals and every second observed, its final sampled loss is bracketed by seconds 8 and 9. Keep just the baseline and seconds 2, 5 and 9. The same readings now permit a last resolved sample at **5, 6, 7 or 8**, or a return too late to confirm loss. A history in which the effect returns at second 12 fits all five readings.

Those three post-baseline times identified the loss label in the earlier [finite dictionary](ContactRead.md). Here we allow any integer hit minus miss response from second 2 onward, preserve the original contact and storage requirements, and retain only the ample-branch contrast as numeric evidence. We count a sample as resolved when the absolute response exceeds 10 µm. A bracket requires three quiet samples after the last resolved sample, with no later return through second 12. Censored means the last resolved sample falls at 10, 11 or 12. Never means none exceeded the threshold.

## What if every second is observed?

Each channel has an offset bounded by 10 − r µm and a residual bounded by r µm. Under stable offsets, the table counts which of eleven synthetic inputs have a unique decision among **all** histories capable of sharing some admissible record with that input.

| Residual bound | Unique decisions | Ambiguous decisions |
|---|---:|---:|
| 0 µm | 11 | 0 |
| 1 µm | 10 | 1 |
| 2 through 10 µm | 1 | 10 |

The one decision that survives at every bound is censoring. A return of 80 µm at second 11 remains above threshold even if two possible contrasts differ by 40 µm. Allow calibration to reset at second 6 and this is the only unique decision even at r = 0. None of the sparse records uniquely determines a decision.

A particular observed record can be more informative. At r = 2 with stable offsets, observing the ordinary curve exactly still fixes the bracket at 8–9. But if that curve is the truth and readings can vary, some allowed records also fit a bracket at 9–10 or censoring. These are distinct questions, as in the [capacity test](ContactBiasBounds.md).

## How the decisions were obtained

For each possible last resolved time, intersect allowed offset intervals for the baseline and all later observed samples that must be quiet. If the candidate itself is observed, check whether a surviving offset permits a resolved response there. An unobserved candidate can be assigned a resolved value. Earlier unconstrained responses can always fit. Test never separately by requiring every post-baseline reading to permit quiet.

An [independent forward calculation](test_contact_bias_loss.py) tracks reachable last resolved times, constructs eligible complete branches and checks the [original decision rule](Witness.md). See the [plan](ContactBiasLossPlan.md) and [all 968 conditions](contact-bias-loss.txt). A numeral in the last column gives the left endpoint. None of these decisions certifies what happened between samples or after follow-up.

[Can three uncertain readings still force censoring?](ContactBiasDecision.md)

# Can an image ranking tell us which exposure preserves the weather effect?

**Even a rule chosen after seeing every answer can recover both rankings for at most eight of the 12 weather pairs.** The rule receives only two labels describing which exposure had lower pooled image error. Access to the actual error values or to the weather could change the answer.

This is a retrospective count from the [existing exposure comparison](WindowResults.md). We read its directions before asking this question. Each weather pair gives four images, one for each order of two weather events and each of two update schedules. The interaction is the difference between schedules in the effect of reversing the weather. We compare 120 seconds against 90 seconds. Each target has three labels, lower error, higher error or a tie within 10⁻¹⁰ RMS.

The two labels in a cell below refer first to continuous shading at closing time and then to continuous shading averaged over the corresponding exposure. For each material separately, group weather pairs by the two labels from pooled image error. Count the label pairs for the interaction within each group.

| Pooled labels | Interaction labels and counts | Best exact matches |
|---|---|---:|
| Lower, lower | Higher/lower × 1 | 1 |
| Tied, lower | Tied/higher × 1 | 1 |
| Higher, higher | Higher/higher × 2 and higher/lower × 1 | 2 |
| Lower, higher | Lower/lower × 1 and higher/higher × 1 | 1 |
| Higher, lower | Lower/lower × 3, lower/higher × 1 and higher/higher × 1 | 3 |

Any fixed rule must give the same answer throughout each row. The most frequent answer attains the largest possible count there. Adding the five maxima gives eight. In particular, the 90-second exposure had lower pooled error at closing and higher pooled error over the matching window in five cases. Those identical labels hid three different recommendations for preserving the interaction.

Simply copying the pooled choice gave the opposite strict ranking for six pairs at closing time and five over the matching exposure. One pair tied on both measures at closing time. Analytic and neural shading produced identical counts on the same 12 pairs. They provide no independent replications.

The [check](check_proxy.py) reads [archived values](window.txt), reconstructs the labels from both RMS and squared contributions, and tests all nine possible answers for every observed input. It keeps every pair in the [original grid](WindowPlan.md) and never fits a new predictor. These counts describe how much information the labels discard on this grid. They say nothing about accuracy on future storms or what a player can see.

## What if we retain every absolute error?

Here is a separate mathematical example. We round a scalar intensity to its nearest integer once per second, then average the rounded samples. The targets are the last unrounded intensity and the mean unrounded intensity in the same window. Both windows end at second 120. This example uses direct intensity rounding. The ice experiment rounds frost before nonlinear shading.

Fix any two pooled labels, one per target. We can hold **all 16 absolute errors** fixed across the four rows, two targets and two durations and still obtain all nine pairs of interaction labels. The missing information is the arrangement of signs across the four rows.

For each target choose the error magnitudes for 90 and 120 seconds in units of 1/30. Use (2, 1) for lower, (1, 1) for tied and (1, 2) for higher pooled error. Give all four rows that same magnitude. Equal signs make their interaction zero. Signs (−, +, +, −) give four times the magnitude. Use the second pattern only at 90 seconds for a lower interaction error at 120 seconds, only at 120 seconds for a higher one, or neither for a tie.

Can one signal per row realize these choices in both windows? Write a and b for its signed closing errors and c and d for its signed matching errors, still in thirtieths. End the signal at 128. Let q be its integer reading and r the rounding residual, so the underlying intensity is q − r.

| Seconds | Sum of q − 128 | Constant r |
|---|---:|---:|
| 1–30 | 4b − 3a | (4d − 3c)/30 |
| 31–90 | 3a | 3c/60 |
| 91–120 | 0 | 0 |

To realize a sum of s, change the first |s| readings of that block by one in its sign direction. The largest required first-block shift count is 11, since each pair of magnitudes is (1, 1), (1, 2) or (2, 1). No residual exceeds 11/30 in magnitude, so rounding always recovers q. In the last 90 seconds the two sums of deviations and residuals are 3a and 3c. Over all 120 seconds they are 4b and 4d. Dividing by the respective durations gives exactly the required errors.

For a capture intended to answer this question, subtract the four signed errors with their schedule and history signs before squaring. Saving only the magnitudes can make this calculation impossible.

The [exact check](nested.py) constructs all 81 combinations and measures them from the samples. This proves ambiguity for bounded scalar signals. It does not show that the weather solver can produce those signals or that the eight-of-twelve limit holds when additional measurements are available.

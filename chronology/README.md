# Does the frost reading improve forecasts when order is known?

The four-bit arrival reading cut mean absolute interaction error by 36.8% on the two-second replay. It also cost seven correct signs out of 508 resolved nights. Weather and order alone predicted a positive interaction every time. The extra reading recovered 14 of the 22 negatives but lost 21 positives. The [same 14 negatives](Joint.md) were correct at ten seconds.

## Comparison

The five-bit budget excludes the initial temperature and three six-field weather blocks. With this shared input the order flag recovers the entire exported weather sequence. We checked exact reconstruction for all 1,024 training branches in each export. The benefit of supplying a frost reading is measured for a particular regression. It does not establish that the reading contains information unavailable to a replay of the original simulator.

We [fixed these controls](Plan.md) after the earlier forecast and direction check. Each of the 512 synthetic training nights supplied two histories with the same weather events in different orders. Four folds kept both histories and actions together. We fitted each regression on 384 nights and predicted the other 128. No new nights entered the analysis.

For each order, response means frost after 180 seconds of idling with automatic defrost minus frost after 180 seconds parked. The interaction is the wet-first response minus the cold-first response. The first three errors below are mean absolute errors in frost units. The next two measure the interaction in registered material outputs at 64 points, using absolute roughness error and Euclidean distance between normal-vector contrasts in the same tangent frame. These are interaction errors, distinct from the material response errors in the [earlier table](../forecast/README.md).

| Two-second replay | Endpoint | Response | Interaction | Roughness | Normal | Balanced sign accuracy |
|---|---:|---:|---:|---:|---:|---:|
| Weather | .2382 | .3549 | .6550 | .2977 | .03457 | 0.0% |
| Flag | .1513 | .2056 | .3586 | .1631 | .01933 | 50.0% |
| WeatherFlag | .0974 | .1687 | .3014 | .1400 | .01587 | 50.0% |
| WeatherFrost | .1682 | .3089 | .5616 | .2589 | .02960 | 47.9% |
| Combined | .0683 | .1156 | .1906 | .0860 | .01029 | 79.7% |
| Swapped | .3560 | .6911 | 1.3768 | .6300 | .07271 | 50.9% |

Weather includes initial temperature and common event information in canonical order. Flag alone fits an intercept and order. WeatherFrost uses four uniform bits without order. Combined uses those bits, weather and order. Swapped reverses only the flag during prediction with the same Combined fit. This creates inconsistent inputs and tests reliance on the flag. It does not estimate a physical intervention.

Adding weather to Flag, adding the arrival reading to WeatherFlag, and adding order to WeatherFrost each lowered all five errors at both steps. Swapping increased all five at both steps. On the ten-second replay, adding the reading to WeatherFlag lowered scalar interaction error from .3089 to .1987 and increased correct negatives from one to 14.

Balanced accuracy averages recall for 486 positive and 22 negative nights. Zero predictions miss both signs. Weather predicts identical branches. At two seconds Combined got 465 positive signs right, reversed 17 and tied four. Swapped got all 22 negatives but only nine positives right. All error averages include the four unresolved nights. Combined still had .3722 scalar interaction error on those four. See [all classes, steps and differences](results.txt).

## What can WeatherFlag learn?

A [post hoc comparison of sign weights](Accuracy.md) found seven fewer correct signs out of 508 resolved nights with the reading at each step. Overall accuracy fell while balanced accuracy rose.

For a common standardized weather vector x and balanced order s = ±1, each unclipped quadratic output has form q(x) + s b(x). The common part q is quadratic and the signed part b is affine. The squared order column is redundant with the unpenalized intercept. For targets m ± d, the paired squared loss is 2(q − m)² + 2(b − d)². Thus two separate regressions with half the original penalty reproduce the output. The constant in b remains penalized because it multiplies s. Clipping endpoints can change the contrast. The observed one-sided predictions do not follow by mathematical necessity.

Run `python chronology/study_controls.py` at the repository root. The program checks this reduction before clipping, the Flag training mean and shrinkage, independent input reconstruction, augmented least squares, centered SVD, alternate material evaluation, group totals and agreement with the earlier Combined scores. The two numerical steps reuse nights. These exploratory controls cannot establish performance on new storms or show that a particular number of bits is necessary.

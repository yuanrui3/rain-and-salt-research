# Gain fitting in a four-image comparison

Follow-up to the [two-visit illustration](RegisteredAppearance.md). Its scores and the image-level scaling rule in the Stanford-ORB implementation are known. Fix these four-image controls before computing their scores. They use no outside data, benchmark code or model predictions.

Use linear, single-channel vectors at two registered sites with positive target values. Targets are A = (1,2), B = (2,1) at both schedules. The first schedule predicts both correctly. For the second schedule test four cases.

* Repeat both predictions.
* Add the same offset (1,0) to both predictions.
* Multiply A by 2 and B by 3.
* Replace both predictions with zero.

Compare unit gain, one jointly fitted scalar across all four vectors and one scalar fitted to each vector. Use nonnegative least squares through zero with the same unit weights on both sites. Where the prediction vanishes take zero as the fitted scalar. No clipping, masks, tone mapping or low-energy substitution. Report sums of squared endpoint errors, squared errors of A minus B summed across schedules and the squared length of the change in that contrast across schedules. Never average the signed differences before squaring.

Check when fitting each image introduces positive contrast drift from a zero starting value, and when it brings positive drift to zero. Retain negative findings. Verify all results by a second exact calculation using the quadratic objective sampled at gains 0, 1 and 2, followed by direct contrasts of the predictions. Check the two-visit illustration independently. The conclusion is about measurement conventions. It does not estimate effects on real imagery or benchmark rankings.

# Calibrating from four off-center readings

Suppose a complete calibration replay gives the four lighting readings but no simultaneous reference at the target time. Can they guide a later choice of timing weights for that same condition? In this synthetic test the answer depends on an assumption about what happened between readings.

With byte frost, the calibrated setting had lower worst regret than the [variance-only rule](SweepRobust.md) on nine of the 12 comparison pairs, tied on one and lost on two, for each material. With continuous frost it won six and lost six. Unlike [transferring one weight across conditions](SweepTransfer.md), this test uses a separate complete, noiseless calibration for each condition. The single-sweep losses are simulated afterward.

**The assumed bracket failed in three continuous cases.** For the analytic material at k = 4 and 7, and the neural material at k = 8, one of 256 central intensities lay outside the interval between its two inner readings by more than 10⁻¹². All three aggregate coefficients and regrets still fell inside the calculated limits. That numerical containment does not restore the premise of the bound.

## What is observable?

Use full offsets. Assume each target intensity lies independently between the readings at −35 and +35 seconds. For the [temporal decomposition](SweepCurvature.md), the target cancels from both the even and odd coefficients. Hence A is observable. In B it enters only through the mean–even term. Let s be the four contrast signs and e the four even coefficients for one site and lamp. The coefficient on the unknown target in branch i is

    (5/91) sᵢ (s·e) / 64.

The divisor averages over 16 sites and four lamps. Evaluate B with every target at its interval midpoint. Add and subtract the sum of coefficient magnitudes times interval half-widths. These endpoints are attainable under the independent intervals by choosing the corresponding endpoint for each target. No physical consistency across lamps is assumed in that box.

## A conditional bound

For each fixed candidate λ, compare expected squared error with any competing λ under the same targets and noise. The constant term cancels. The difference is affine in B and in the shared fraction of the fixed noise variance. Maximizing over competing weights gives a convex regret function. Its largest value on the rectangle occurs at one of four corners. Minimize this worst regret over λ in [0, 1/3]. Only then evaluate with the actual central images.

A constructed failure needs only one branch. Let its four readings be (1, 0, 0, 1) and all other readings zero. The bracket forces a central value of zero. A central excursion to one produces exactly the same four inputs but changes B. Thus this calibration cannot certify its own premise.

## All results

Columns give k, number of invalid target entries, indicators that B or regret exceeded its allowed range, chosen λ, conditional upper bound, actual worst regret and variance-only worst regret. The two indicators use tolerance 10⁻¹⁷. Summary counts compare the last two regrets at tolerance 10⁻¹⁶, excluding the k = 8 control.

```
reference continuous
2 0 0 0 0.211324713 1.82192933e-10 1.82191166e-10 1.82190711e-10
3 0 0 0 0.211323899 1.82203407e-10 1.82193246e-10 1.82190359e-10
4 1 0 0 0.211320817 1.82243134e-10 1.82200772e-10 1.8218868e-10
5 0 0 0 0.211312791 1.82352916e-10 1.82219857e-10 1.82183795e-10
6 0 0 0 0.211298249 1.82584702e-10 1.82253776e-10 1.82174273e-10
7 1 0 0 0.211282757 1.8296514e-10 1.82288835e-10 1.82163038e-10
8 0 0 0 0.211288485 1.83437342e-10 1.82272483e-10 1.82163775e-10
9 0 0 0 0.211365625 1.83789524e-10 1.82085989e-10 1.82207801e-10
10 0 0 0 0.211600344 1.8360446e-10 1.81523595e-10 1.82346889e-10
11 0 0 0 0.212101237 1.82351013e-10 1.80326376e-10 1.82645823e-10
12 0 0 0 0.212885699 1.80320326e-10 1.78499825e-10 1.83160379e-10
13 0 0 0 0.213812034 1.7902264e-10 1.76478573e-10 1.83904771e-10
14 0 0 0 0.214936227 1.7751753e-10 1.74041175e-10 1.84824173e-10
win-tie-loss 6 0 6
reference byte
2 0 0 0 0.211341343 1.81883274e-10 1.81883274e-10 1.81932469e-10
3 0 0 0 0.210891253 1.82263304e-10 1.82263304e-10 1.83013575e-10
4 0 0 0 0.207091493 1.84211324e-10 1.84211324e-10 1.91742013e-10
5 0 0 0 0.211324865 1.82190728e-10 1.82190728e-10 1.82190728e-10
6 0 0 0 0.203493048 1.40227083e-10 1.40227083e-10 1.55884978e-10
7 0 0 0 0.20116691 3.62687607e-10 3.62682453e-10 3.16270878e-10
8 0 0 0 0.312996979 3.48845046e-11 3.48845046e-11 4.02816196e-10
9 0 0 0 0.212655838 5.74095288e-11 5.74095288e-11 6.08459053e-11
10 0 0 0 0.160623366 1.31680192e-09 1.31669308e-09 8.14796619e-10
11 0 0 0 0.0673517184 6.33352979e-10 4.48599087e-10 1.67233809e-09
12 0 0 0 0.145871251 5.04115433e-10 1.41007068e-10 5.93379079e-10
13 0 0 0 0.164250118 5.1177648e-09 1.22323177e-09 1.91254898e-09
14 0 0 0 0.201255468 2.13717754e-08 9.58807963e-09 1.01723657e-08
win-tie-loss 9 1 2
neural continuous
2 0 0 0 0.211324715 1.8219291e-10 1.82191161e-10 1.82190711e-10
3 0 0 0 0.211323907 1.82203298e-10 1.82193221e-10 1.8219036e-10
4 0 0 0 0.21132084 1.82242822e-10 1.82200707e-10 1.82188686e-10
5 0 0 0 0.21131283 1.82352316e-10 1.82219757e-10 1.8218381e-10
6 0 0 0 0.211298287 1.82583772e-10 1.82253675e-10 1.82174286e-10
7 0 0 0 0.211282695 1.82964538e-10 1.82288984e-10 1.82163003e-10
8 1 0 0 0.211288136 1.83438525e-10 1.82273348e-10 1.82163599e-10
9 0 0 0 0.211364732 1.83794889e-10 1.8208823e-10 1.82207377e-10
10 0 0 0 0.211598814 1.83615896e-10 1.81527488e-10 1.82346215e-10
11 0 0 0 0.212101644 1.82347565e-10 1.80324545e-10 1.82645203e-10
12 0 0 0 0.212888757 1.80302239e-10 1.78490962e-10 1.8316061e-10
13 0 0 0 0.213816425 1.79013302e-10 1.76467838e-10 1.83907131e-10
14 0 0 0 0.214945028 1.77499817e-10 1.74020799e-10 1.8483004e-10
win-tie-loss 6 0 6
neural byte
2 0 0 0 0.21134089 1.81891786e-10 1.81891786e-10 1.81939628e-10
3 0 0 0 0.210896169 1.8226249e-10 1.8226249e-10 1.83004227e-10
4 0 0 0 0.207148918 1.84163341e-10 1.84163341e-10 1.91589057e-10
5 0 0 0 0.211324865 1.82190728e-10 1.82190728e-10 1.82190728e-10
6 0 0 0 0.203569933 1.40314019e-10 1.40314019e-10 1.55805396e-10
7 0 0 0 0.201140418 3.62039504e-10 3.62035711e-10 3.15572405e-10
8 0 0 0 0.312727274 3.52589624e-11 3.52589624e-11 4.01644987e-10
9 0 0 0 0.21266823 5.74894723e-11 5.74894723e-11 6.0958498e-11
10 0 0 0 0.160670389 1.31338644e-09 1.3132434e-09 8.1277661e-10
11 0 0 0 0.0673480518 6.32223855e-10 4.48167069e-10 1.67074883e-09
12 0 0 0 0.145905096 5.04926852e-10 1.4132829e-10 5.93520336e-10
13 0 0 0 0.164283307 5.1177971e-09 1.22225135e-09 1.91076548e-09
14 0 0 0 0.201247812 2.13747709e-08 9.59471513e-09 1.01797818e-08
win-tie-loss 9 1 2
```

Run `python -B acquisition/test_sweep_bracket.py` for the [planned checks](SweepBracketPlan.md). Independent signed measurement operators construct the extreme target images. Direct quadratic scoring and numerical minimization verify the bounds at the extremes and at interior choices. The exercise uses previously studied simulated durations and a hypothetical noise model.

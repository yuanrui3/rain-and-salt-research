# Using intact measurements to cancel shared noise

A missing sweep makes the four branches sample time differently. We can compensate by adjusting weights in the three intact branches using only timestamps, contrast signs and a noise ratio. In this synthetic example the adjustment cancels a shared error exactly at one endpoint while retaining all intact measurements. The price is more sensitivity to independent noise.

For the neural material with continuous frost at full offsets, the worst noiseless RMS error over 1,248 losses was 2.879 millionths when only the affected branch changed weights. It fell to 1.991 millionths with equal-component weights and 2.086 millionths with shared-only weights. With byte frost at full offsets the worst error remained 522.685 millionths to the precision shown. The weights minimize a variance criterion. They cannot guarantee the smallest error from a nonlinear response.

## A joint solution

Use [one missing sweep](SweepRepair.md) and the [same noise model](SweepNoise.md). Work separately per lamp. Let u be four equal weights. Each branch needs unit total and zero mean time. Write its weights as u plus a correction perpendicular to both the constant and time vectors. For the affected branch b, the correction must equal −1/4 at the missing entry. Let h be the minimum-norm such correction. It is the three-read solution padded with a zero at the missing sweep, minus u.

Let sⱼ be the ±1 sign of branch j in the contrast. With private standard deviation p and shared standard deviation c, set

    λ = c² / (p² + 3c²)
    affected weights = u + h
    intact weights for j = u − sⱼ sᵦ λ h.

The ratio is specified before evaluating images. A [sensitivity analysis](SweepRobust.md) allows the ratio to be unknown. When both noise components vanish we still compare the three fixed weight settings. The variance alone then gives no preference.

To see why this works, multiply each correction by its branch sign relative to b. Denote the affected correction by z and the three signed intact corrections by vⱼ. The private variance is p² times 1 + ‖z‖² + Σ‖vⱼ‖². The shared variance is c² times ‖z + Σvⱼ‖² because the uniform terms cancel. For a fixed sum, equal vⱼ minimize the private term. Minimizing the remaining quadratic gives vⱼ = −λ z. The objective then increases with ‖z‖² for p positive, so z = h. For shared noise alone choose zero sum including z and minimize total squared weights among those solutions, again giving h with λ = 1/3.

Both time constraints hold because all branches share a lamp's nominal offsets. Every entry of h lies between −1/4 and 3/4. Since λ ≤ 1/3, intact weights are nonnegative. The affected weights are nonnegative by the three-read construction. This derivation assumes one common timing pattern per lamp and one isolated loss.

## Results

The first rows give λ and the average coefficients multiplying p² and c². If K is the average squared norm of h, they are 1 + (1 + 3λ²)K and (1 − 3λ)²K. At λ = 1/3 the second vanishes.

For each condition the first three numbers are average noiseless squared errors at λ = 0, 1/4 and 1/3. Next are maximum noiseless RMS errors in the same order. The final three numbers are differences in expected mean squared error. Negative favors the adjustment.

1. Equal components, λ = 1/4 minus λ = 0.
2. Shared only, λ = 1/3 minus λ = 0.
3. Shared only, λ = 1/3 minus common deletion.

Each active component has standard deviation 0.0001 in dimensionless response units. Designs and loss positions have equal weight. Common deletion cancels shared noise too, but its remaining times need not be centered. At quarter offsets with byte frost the two shared-noise cancellation policies tie.

```
lambda 0 827/728 99/728
lambda 1/4 13529/11648 99/11648
lambda 1/3 215/182 0
reference continuous 1.0 2.6653984e-12 1.92918112e-12 1.98225413e-12 2.87726801e-06 1.99218628e-06 2.08450881e-06 -1.0206538e-09 -1.36057325e-09 -3.0093421e-10
reference continuous 0.5 1.66571321e-13 1.20571599e-13 1.23888621e-13 7.1923067e-07 4.97951092e-07 5.21094829e-07 -1.01996358e-09 -1.35993279e-09 -7.53995198e-11
reference continuous 0.25 1.04104563e-14 7.53569018e-15 7.74300341e-15 1.79800406e-07 1.24478123e-07 1.30271038e-07 -1.01992046e-09 -1.35989278e-09 -1.88602503e-11
reference byte 1.0 1.92884345e-07 1.92184631e-07 1.92044776e-07 0.000525476007 0.000525476007 0.000525476007 -1.71963233e-09 -2.19946005e-09 -1.22476823e-08
reference byte 0.5 1.59603078e-09 1.59182309e-09 1.59489739e-09 4.7809988e-05 4.7809988e-05 4.7809988e-05 -1.02412527e-09 -1.36102349e-09 -2.8887681e-10
reference byte 0.25 0 0 0 0 0 0 -1.01991758e-09 -1.35989011e-09 0
neural continuous 1.0 2.66678011e-12 1.93189698e-12 1.98504822e-12 2.87904545e-06 1.99092237e-06 2.08633674e-06 -1.02065247e-09 -1.36057184e-09 -3.00898058e-10
neural continuous 0.5 1.66657564e-13 1.20741242e-13 1.24063147e-13 7.19673468e-07 4.97634758e-07 5.21553568e-07 -1.0199635e-09 -1.3599327e-09 -7.539031e-11
neural continuous 0.25 1.04158447e-14 7.54629136e-15 7.75390966e-15 1.79911313e-07 1.24399001e-07 1.30385939e-07 -1.01992045e-09 -1.35989277e-09 -1.88579371e-11
neural byte 1.0 1.92184314e-07 1.91487807e-07 1.91348717e-07 0.000522685182 0.000522685182 0.000522685182 -1.71642456e-09 -2.19548767e-09 -1.22011666e-08
neural byte 0.5 1.58375654e-09 1.57958121e-09 1.58263187e-09 4.73975618e-05 4.73975618e-05 4.73975618e-05 -1.02409291e-09 -1.36101478e-09 -2.8665521e-10
neural byte 0.25 0 0 0 0 0 0 -1.01991758e-09 -1.35989011e-09 0
```

Run `python -B acquisition/test_sweep_joint.py` for the [planned checks](SweepJointPlan.md). A constrained least-squares solve with an explicit missing entry checks the formula. Impulses verify both variance terms, and chronological indexing checks the signed responses. The example uses a single simulated weather pair and hypothetical noise. No camera calibration or field accuracy is inferred.

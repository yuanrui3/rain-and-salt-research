# A weight chosen on one weather pair can lose on ten others

With eight-bit frost, the [setting chosen on the equal-duration pair](SweepRobust.md) had higher worst regret than **both fixed alternatives on 10 of 12 other pairs**. It won on k = 7 and k = 10. The analytic and neural materials showed the same directions. A [temporal decomposition](SweepCurvature.md) isolates the contributions to the error curve. With continuous frost the transferred setting beat the variance-only rule seven times and lost five times. It beat 0.25 on all 12 continuous pairs.

The sizes of the differences matter. At k = 9 with neural byte frost, transferring the setting raised worst regret from 6.096 × 10⁻¹¹ for the variance-only rule to 4.722 × 10⁻¹⁰. At the same k with continuous frost the two regrets were nearly equal, 1.822 × 10⁻¹⁰ and 1.818 × 10⁻¹⁰ respectively. These are differences in expected squared lighting error relative to the best weight for each possible noise mixture. They do not measure perceptibility.

## What was transferred?

Use the [previous synthetic duration grid](WindowPlan.md). Event A lasts 450k seconds and event B fills the remainder of 7,200 seconds. Compare AB with BA followed by 40 minutes of common weather in one or four updates. Evaluate instantaneous lighting at offsets −105, −35, 35 and 105 seconds around the target, 120 seconds into the continuous continuation. This calculation uses full offsets and a single missing sweep. It does not integrate an exposure.

For each material and precision choose λ using only the equal-duration k = 8 control, then keep it fixed on all other pairs. The alternatives use 1/(3 + √3) and 0.25. For each candidate and each duration pair, average expected squared contrast error over 1,248 loss positions. At each shared-noise fraction subtract the minimum for that pair in the same one-parameter family. Take the larger regret at the two endpoints, which suffices by convexity. The total noise variance is 10⁻⁸. No fitting used the other 12 pairs.

## Results

Headers give the transferred weight. Columns give k and worst regret for the transferred, variance-only and equal-component settings. Each summary gives wins, ties and losses for transfer against the variance-only rule, then against the equal-component rule. The absolute tolerance is 10⁻¹⁶ in squared response units.

```
reference continuous 0.2114695171
2 1.82439634e-10 1.82190711e-10 2.54978774e-10
3 1.824369399e-10 1.821903588e-10 2.549760408e-10
4 1.824260813e-10 1.821886799e-10 2.54965086e-10
5 1.823923076e-10 1.821837952e-10 2.549309329e-10
6 1.823060411e-10 1.821742735e-10 2.54842996e-10
7 1.82114872e-10 1.82163038e-10 2.546457792e-10
9 1.817756816e-10 1.822078014e-10 2.534905746e-10
10 1.819143507e-10 1.823468888e-10 2.521630744e-10
11 1.822125456e-10 1.826458229e-10 2.499896027e-10
12 1.82725933e-10 1.831603794e-10 2.46714663e-10
13 1.834686774e-10 1.839047706e-10 2.422424885e-10
14 1.843860338e-10 1.84824173e-10 2.368106049e-10
win-tie-loss 7 0 5 12 0 0
reference byte 0.3129969789
2 3.99530016e-10 1.819324689e-10 2.546895617e-10
3 4.014785936e-10 1.830135751e-10 2.561309852e-10
4 4.179212057e-10 1.917420128e-10 2.675247283e-10
5 3.996735071e-10 1.821907284e-10 2.549793956e-10
6 4.343500184e-10 1.558849778e-10 2.453550172e-10
7 1.033051016e-10 3.162708778e-10 1.678124172e-10
9 4.742969745e-10 6.084590534e-11 1.654385158e-10
10 9.725100126e-11 8.147966192e-10 4.96412425e-10
11 2.7538958e-09 1.672338094e-09 2.062547753e-09
12 1.914279996e-09 5.933790792e-10 1.007194932e-09
13 3.916293111e-09 1.912548983e-09 2.591794192e-09
14 1.663026783e-08 1.01723657e-08 1.250916566e-08
win-tie-loss 2 0 10 2 0 10
neural continuous 0.2114692184
2 1.824391244e-10 1.821907108e-10 2.549787801e-10
3 1.824364467e-10 1.821903597e-10 2.549760638e-10
4 1.824256402e-10 1.821886859e-10 2.549651623e-10
5 1.823919922e-10 1.821838097e-10 2.549311386e-10
6 1.823059638e-10 1.821742863e-10 2.54843451e-10
7 1.821151581e-10 1.821630029e-10 2.546466254e-10
9 1.817761493e-10 1.822073765e-10 2.534922404e-10
10 1.819145702e-10 1.823462149e-10 2.521643029e-10
11 1.822128202e-10 1.826452032e-10 2.499883332e-10
12 1.827270577e-10 1.831606096e-10 2.467068327e-10
13 1.834719309e-10 1.839071311e-10 2.422219299e-10
14 1.843927906e-10 1.848300402e-10 2.367705847e-10
win-tie-loss 7 0 5 12 0 0
neural byte 0.3127272745
2 3.988446919e-10 1.819396282e-10 2.546975781e-10
3 4.007665244e-10 1.830042268e-10 2.561179022e-10
4 4.169501648e-10 1.915890567e-10 2.673347515e-10
5 3.989850194e-10 1.821907284e-10 2.549793956e-10
6 4.330005717e-10 1.558053959e-10 2.451709914e-10
7 1.036179146e-10 3.155724049e-10 1.67371363e-10
9 4.72249344e-10 6.095849803e-11 1.654099582e-10
10 9.832262523e-11 8.127766096e-10 4.950626277e-10
11 2.74810644e-09 1.670748831e-09 2.060566883e-09
12 1.909470472e-09 5.935203356e-10 1.007222742e-09
13 3.907517085e-09 1.910765481e-09 2.589717768e-09
14 1.662255554e-08 1.017978176e-08 1.251787427e-08
win-tie-loss 2 0 10 2 0 10
```

Run `python -B acquisition/test_sweep_transfer.py` for the [planned checks](SweepTransferPlan.md). These compare the physical states and lighting to scalar calculations, recover the calibration case and reconstruct the two endpoint costs from constrained weights. Numerical minimization checks the regrets. These are previously examined synthetic durations in one family. The comparison cannot estimate performance on independent storms or a real capture system.

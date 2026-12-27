# Centering the three surviving readings in time

In this synthetic replay, a weighted average of the three surviving readings beat both [deletion rules](SweepMissing.md) for **all 1,248 isolated losses** with continuous frost, at each speed and for each material. At full offsets the worst neural error fell from 99.31 millionths with all available readings or 18.12 millionths with common deletion to 2.88 millionths.

Two costs qualify that result. With byte frost at full offsets the weighted estimator lost to the available-data mean in 426 neural cases and 444 analytic cases. Even its lower maximum error was only slightly below common deletion. And if each reading has independent noise of equal variance, weighting increases the affected lamp's variance by up to 37.5% relative to an equal three-read mean.

## Weighting rule

Only the affected branch changes. For each lamp use the three surviving nominal offsets tᵢ in units of 35 seconds at full speed. Let S be their sum and Q their sum of squares. Use

    wᵢ = (Q − S tᵢ)/(3Q − S²).

The weights sum to one and their weighted time is zero, removing any affine drift. Multiplying all offsets by the same positive factor leaves the weights unchanged. The weights lie in the span of the constant and time vectors. Any other feasible vector adds an orthogonal component, so these weights uniquely minimize the sum of squares.

Each lamp originally has two opposite pairs. Removing one time leaves a pair ±a and another time b. Then 3Q − S² = 6a² + 2b² is positive. The numerator for b is 2a², and the smaller numerator for the pair is 2a² + b² − |ab|, also positive. Under the stated noise model the variance ratio is three times the sum of squared weights. No noise was added to the scores. The [noise comparison](SweepNoise.md) varies private and shared errors.

## All cases

Each row gives material, representation, offset scale, maximum RMS error under available, common deletion and weighted rules, then weighted wins, ties and losses against available and against common deletion. The last count gives designs out of 78 whose weighted maximum was strictly below both alternatives. Each design contributes 16 losses. Tolerance is 10⁻¹⁰.

```
variance 1.01785714286 1.375
reference continuous 1.0 9.968940554e-05 1.815165169e-05 2.877268007e-06 1248 0 0 1248 0 0 78
reference continuous 0.5 4.957399434e-05 8.957376993e-06 7.192306704e-07 1248 0 0 1248 0 0 78
reference continuous 0.25 2.4721241e-05 4.450267028e-06 1.798004065e-07 1248 0 0 1248 0 0 78
reference byte 1.0 0.000531859932 0.0005255887495 0.0005254760074 804 0 444 1104 0 144 78
reference byte 0.5 5.105087102e-05 5.105087102e-05 4.780998803e-05 230 936 82 860 0 388 78
reference byte 0.25 0 0 0 0 1248 0 0 1248 0 0
neural continuous 1.0 9.931494667e-05 1.812279345e-05 2.879045448e-06 1248 0 0 1248 0 0 78
neural continuous 0.5 4.93867816e-05 8.942705794e-06 7.196734685e-07 1248 0 0 1248 0 0 78
neural continuous 0.25 2.462764141e-05 4.442875127e-06 1.799113126e-07 1248 0 0 1248 0 0 78
neural byte 1.0 0.0005286014491 0.000522805147 0.0005226851823 822 0 426 1104 0 144 78
neural byte 0.5 5.045297242e-05 5.045297242e-05 4.739756182e-05 226 936 86 856 0 392 78
neural byte 0.25 0 0 0 0 1248 0 0 1248 0 0
```

Run `python -B acquisition/test_sweep_repair.py` for the [planned checks](SweepRepairPlan.md). The test projects the equal mean onto the constraints, checks the null direction, simulates affine drift and reconstructs every signed error. This exploratory rule uses one constructed weather pair, four complete sweeps before one isolated loss and a fixed lighting model. No real capture performance was measured.

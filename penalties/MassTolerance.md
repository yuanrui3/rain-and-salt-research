# The rounded 0.483% transfer still reverses both continuous comparisons

Using the [same selected transfer](SharedMass.md) at exactly 483/100000 of total weight, the smaller continuous RMS change in magnitude was about 670 times the 10⁻⁹ reporting tolerance. Thickness drift stayed lower and both byte shading drifts stayed higher under the higher interaction weight. Under these weights, [combining two lamps](TransferSky.md) gave a different ranking from averaging their individual scores.

The four columns of letter and signed RMS change give the original weights, exact tie witness, interior witness and rounded interior witness in that order. L means lower, T tied and H higher. Each change subtracts the lower interaction weight's RMS from the higher weight's RMS. The exact tie witness refers to the minimum under exact signs. It need not minimize the mass required to reach a tolerance band.

```
ice L -1.00791522e-04 L -1.01074486e-04 L -1.01176162e-04 L -1.01176336e-04
byte_rough H +1.09310069e-04 H +1.10224600e-04 H +1.10556603e-04 H +1.10557172e-04
byte_normal H +1.84052938e-05 H +1.86113339e-05 H +1.86865698e-05 H +1.86866991e-05
continuous_rough H +1.03687597e-05 L -9.39474917e-07 L -5.04144895e-06 L -5.04848586e-06
continuous_normal H +1.84594436e-06 T +0.00000000e+00 L -6.68755612e-07 L -6.69902461e-07
```

For squared scores a and b and tolerance t, the root difference exceeds t in magnitude exactly when |b − a| − t² is positive and its square exceeds 4t² min(a,b). This follows by isolating the smaller root and squaring only after checking the sign. The [calculation](mass_tolerance.py) compares exact ratios against direct roots at 60 decimal digits. Run `python -B penalties/test_mass_tolerance.py` for the [boundary checks](test_mass_tolerance.py). This [retrospective check](MassTolerancePlan.md) addresses numerical reporting on fixed synthetic examples only.

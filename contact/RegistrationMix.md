# A single wrong join reverses the comparison repeatedly

[Plan](RegistrationMixPlan.md) · [Two attempted orders](registration-mix.txt) · [Calculation](registration_mix.py) · [Checks](test_registration_mix.py)

The [first four orders](RegistrationTrace.md) missed a simultaneous reversal. We then varied the weight on the earlier state. At 2% weight for three seconds and 98% for seven seconds, one permutation moved **78 of 221** stamped rows to axial neighbours. It preserved every paired depth and both endpoint error averages at all nine times.

The table minus neural normal error gap became **+2.560 millionths** at three seconds and **+3.670 millionths** at both seven and eight seconds. The registered gaps were negative. The last two states are identical.

This order was deliberately selected using the errors. It proves a ranking can change even if the same mistaken join is used throughout. It gives neither a minimum count nor an estimate of the risk in a real pipeline.

[How many rows are necessary?](Linkage.md)

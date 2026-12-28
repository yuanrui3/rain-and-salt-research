# Can a shared lookup reverse the pooled result?

[Plan](DriftOrderFormPlan.md) · [Exact counts](drift-order-form.txt) · [Calculation](drift_order_form.py)

Use one scalar lookup for all storms. Subtract the closed output from every key. Sum the [quadratic matrices](DriftOrderKeys.md) for both minus main before evaluating the lookup. Dividing by 164 gives a difference of mean squares whose sign also orders pooled RMS. Here signs are exact, without a tolerance.

Exact rational changes of basis diagonalize each form. When every diagonal vanishes but a cross term remains, adding the two corresponding basis vectors gives a nonzero pivot. We check the full basis and its Gram matrix using direct schedule increments. Of 164 local forms, 136 force equality, 14 permit only higher drift or equality, 4 permit only lower drift or equality and 10 allow both strict signs.

The pooled form has 22 positive, 13 negative and 154 zero directions on 189 nonclosed keys. Start every output at 0.25 and raise just one to 0.75. Raising the key with gate 1 and byte 25 gives a summed difference of −1/4. Raising instead the key with gate 0x1.d077f3858cda1p-3 and byte 4 gives +1/4. Thus the mean differences are −1/656 and +1/656. A constant lookup ties. Single keys already suffice.

This is a possibility result for arbitrary shared tables. The examples need not describe a smooth or physically plausible material. The counts of directions give no probability of a reversal and imply no change to the [observed neural ranking](DriftOrderPairs.md).

[Can increasing responses reverse the comparison?](DriftOrderSteps.md) · [Slope bounds](DriftOrderSlope.md) · [Exact grid bracket](DriftOrderBox.md)

# Even increasing readouts can disagree

[Plan](DriftOrderStepsPlan.md) · [Exact sign counts](drift-order-steps.txt) · [Calculation](drift_order_steps.py)

Does the [pooled reversal](DriftOrderForm.md) require assigning arbitrary values to isolated keys? On the same 164 inspected pairs, let the scalar output be 1/4 + gate × f(byte)/2. For each threshold t from 1 through 255, set f to one at or above t and zero below it. We compare the sum of squared signed drifts for both minus main using exact dyadic gate values.

| Pooled comparison | Thresholds | First threshold |
| --- | ---: | ---: |
| Lower | 11 | 26 |
| Equal | 225 | 1 |
| Higher | 19 | 5 |

The zero control ties. The linear ramp x/255 gives higher drift for both. This ramp is the average of the steps at every byte, since exactly x steps are active. Squaring the resulting contrasts is nonlinear.

Mix each of steps 26 and 5 equally with the ramp. Each mixture increases strictly with the byte at every positive fixed gate. Step 26 mixed with the ramp still gives lower pooled drift, while step 5 mixed with the ramp gives higher drift. Thus increasing response alone cannot settle the ranking. These functions may change sharply between adjacent codes. They establish no reversal for the trained network or for future storms.

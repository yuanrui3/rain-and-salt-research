# Identical observations over 150 ms can yield different decisions

Give a filter the same four bits, 0001, and the same total time between first and last image. With gaps of 40, 50 and 60 ms, the estimated probability of obstruction is **0.51372**. Reverse the gaps and it is **0.45904**. The decision at 1/2 changes. A filter assuming a regular 50 ms clock reports **0.48822** in both cases.

This is an intentionally sensitive synthetic test. The [plan](CadencePlan.md) chose the switch rate near a threshold found in the [equal-spacing example](../vision-order/README.md). It is not an estimate of glass behavior or camera jitter. We fed invented observations to an analytical model, never to openpilot.

## Separating the two clocks

We supplied invented camera and model events to the existing [window constructor](windows.py). Each stream had more than two seconds of valid history. Only the last four relative main capture times entered this test. The binary observation words were supplied separately. Changing the later model values preserved the earlier input history. No lane probabilities were used as obstruction measurements.

In the artificial model the hidden state switches with probability 1/25 in 10 ms and each observation has an independent 1/4 chance of being wrong. After k steps the prior departure from 1/2 shrinks by (23/25)ᵏ. A longer final interval therefore leaves less weight on the three older zeros. The index-based calculation takes k = 5 every time. Both forecasts see the same ordered bits.

## What changed and what did not

* In nine of the 27 schedules, the two forecasts disagreed at 1/2. All nine had a final gap of 60 ms. Only 0001 and 1110 changed votes. Neither had an alternate past ordering with the same count. This does not establish a loss of count equivalence for other clocks.
* The two clocks agreed exactly on a uniform 50 ms schedule. The largest mean Brier penalty for the index clock was about 0.0004423, at uniform 40 ms, where **no vote changed**. Correct timing minimizes mean loss by construction because it uses the known transition law.
* For a controlled hidden sequence 1110 the first clear sample was called obstructed with probability 9/16 by the nominal clock. With a final gap of 60 ms this fell to 1/4 under the elapsed-time model. This one-sample probe cannot replace the independently labeled two-second recovery endpoint.

The [complete table](CadenceTable.md) gives all conditional measurements. The schedule count is a design count, never a prevalence estimate. There were no measured devices, road conditions or driving outcomes.

Run `python3 -IB verify_cadence.py` here. [The generator](cadence.py) compares the transition formula with elementary time steps, verifies posterior calibration under the model, and checks the expected squared-error difference. [A second check](verify_cadence.py) reproduces the displayed table and checks every threshold vote with integer weights. Its initial import used a nonexistent function name and failed before evaluation. Correcting the import preserved the saved table and all 432 decisions passed.

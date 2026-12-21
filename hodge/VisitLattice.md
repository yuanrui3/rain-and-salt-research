# When can the predictor forget its history?

This mathematical control uses invented scalar values. It leaves the [recording experiment](VisitPlan.md) and its adaptive residual peaks unchanged.

## Translation on a fixed grid

Use one fixed quantization step and express the input x in those units. If the decoded predictor is an integer k, then coding the residual and adding it back gives k + Q(x − k). This agrees with direct coding for all x and k precisely when Q commutes with integer translation. For Q(x) = floor(x + 1/2), the integer k passes through the floor and cancels. The result extends component by component to a common lattice in fixed basis coordinates. It also applies over a sequence by induction, provided every predictor stays on that lattice, every residual fits and arithmetic is exact.

Three conditions matter.

* **Ties.** With ties to even, Q(1/2) = 0, but 1 + Q(−1/2) = 1. Shifting an input by an odd number of steps can change which neighbour is even.
* **Range.** With signed codes from −7 to 7, moving from −7 to 7 needs a residual of 14. Silently clipping it to 7 gives 0 after addition.
* **Scale.** A previous coordinate of 1/4 lies off a new unit grid. At x = 0, adding back 1/4 after rounding −1/4 leaves 1/4. There is no tie or overflow.

## Preserve the absolute target exactly

One simple alternative in exact arithmetic is to quantize the **current absolute target** first. For a whole field, let q be its representable integer vector. Express the previous reconstruction in the current units with a deterministic integer prediction p known at both ends. If every entry of q − p fits, send that residual. Otherwise send q with an absolute tag. On either path the decoder obtains exactly q. The predicted integers may even be poor. Agreement on p is what matters. A zero-scale block needs a shared convention such as p = q = 0.

This is an identity about integers. It preserves an absolute codec's errors too. It requires that both ends obtain the target scales and match the predictor, including any rescaling. A delta can still depend on the recording schedule, so comparing payload bytes would be the wrong test of identical displayed fields. With equal-width digits and the same tags there is no direct byte saving. Any claim that residuals become cheaper under entropy coding would need an actual stream measurement.

Run `python hodge/test_visit_lattice.py` for exact eighth-step inputs, all 15 predictors, the three counterexamples and a whole-vector fallback. No stamp scores or claim of a new compression method.

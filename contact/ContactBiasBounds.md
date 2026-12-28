# Does a zero reading certify that storage left the surface unchanged?

Suppose limited and ample storage give the same observed level at every time, for hit and miss alike. If each channel keeps its offset and its residual error is bounded by 2 µm, the largest true discrepancy consistent with these readings is 8 µm. Yet if the true difference is zero and the readings can vary, another history with a discrepancy of 16 µm can share one possible record. The first statement conditions on particular readings. The second asks whether **every** allowed record from a known history would settle the question.

We retained only limited minus ample differences per command. We assumed true agreement before second 6 and kept the original identity and event requirements separate. We allowed arbitrary integer discrepancies afterward. Thus the [eleven-history test](ContactBias.md) can succeed while this one remains ambiguous.

## Sharp bounds on the largest discrepancy

Write r for the residual bound in micrometres per reading and 10 − r for its offset bound. For observations equal to the tabulated values, use E = 2r and B = 2(10 − r) because we subtract two levels. For two histories that may share an observation, double both allowances. With persistent calibration, agreement before eviction limits the effective offset D to min(B, E). If calibration resets at second 6, use D = B.

Within a command let P be the largest absolute tabulated difference from second 6 onward. Let H be half the range rounded upward. The smallest possible true peak is max(0, H − E, P − D − E). The largest is P + D + E. Take the larger of the two command bounds at each end.

To see why the lower end is attainable, center the two extreme readings by subtracting their midpoint rounded to the nearest integer and clipped to the allowed offset interval. The remaining peak is max(H, P − D). Independent errors can remove another E, down to zero. For the upper end, choose the offset and residual to enlarge a reading of greatest magnitude. The channels for the two commands are independent here.

## What can be certified?

With a stable offset and r = 0, all eleven histories admit only their original capacity decision under the shared-record test. At r = 2, five always exceed 10 µm and six are ambiguous. By r = 4, just three always exceed 10 µm. A reset can hide a constant 40 µm shift even at r = 0. A shift of 40 µm that later returns to zero still forces a peak of at least 20 µm in that setting.

See the [484 rows](contact-bias-bounds.txt), [plan](ContactBiasBoundsPlan.md) and [independent endpoint constructions](test_contact_bias_bounds.py). These bounds concern sampled levels. They do not certify physical contact, the cause of a change or behavior between samples.

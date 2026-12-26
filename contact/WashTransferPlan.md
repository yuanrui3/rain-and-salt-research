# Does the integer archive reproduce the stamped film?

This is a retrospective interoperability check against the [published replay](../footprint/replay.py), whose film histories are already available. Freeze before comparing the new [staircase archive](WashTransfer.md) against those histories.

Use the original unshifted grid of 221 sites, both wash orders, stamp present or omitted, and endpoints 2, 3, 7, 8, 10, 12, 13, 14 and 16 seconds. Keep the earlier event order, half-open intervals (start, end], mask and drying onset. Use cap 255 and units of 1/16 mm. Start with zero or four units. Stamp adds eight inside the ellipse and wash applies floor halving at x ≤ 0. Apply one negative step at each integer second from 9 through the endpoint, with a complete clear at 14. Eviction at 16 changes only the separate record flag. Track the flag from the event history independently of film.

For every endpoint compare the composed transfer applied to the starting value with the scalar reference and the vector replay using 1, 2, 4 and 8 equal time partitions. Require exact equality of all depths and signed stamp contrasts, and exact agreement of record flags. Independently replay every integer starting value from 0 to 255 through the discrete events and compare with the transfer. Check sequential and balanced composition of the same event list. Report counts, maximum absolute errors and the first disagreement if present. Do not change precision or masks on failure. The primary criterion is zero depth mismatches at the prescribed initial conditions.

For a negative control compare floor division to exact half units on all 256 possible inputs to a single wash. Report the mismatch count and maximum error separately. Do not extend a successful fixed-grid check to other initial conditions, arbitrary endpoints, realistic water removal or physical contact.

## Reference timing

The existing footprint scalar helper assumes both events have already occurred. For endpoints before the second event use the same scalar formula with each contribution gated by its event time. For later endpoints also check the helper directly. The stamp contrast means present minus omitted at the same wash order. Count scalar comparisons once per site and endpoint for each branch and order, vector comparisons once per partition, and record comparisons once per vector call. For each comparison family report the number checked, number unequal and largest absolute discrepancy. Use millimeters for continuous comparisons and integer units for the discrete replay.

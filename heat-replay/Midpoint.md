# Why a midpoint can minimize average error yet miss a worst-case target

Consider a fixed partition of initial heat into bins. Within each bin assign uniform weight to heat. At each observation the target is a discrete symbol, such as a coverage and frost pair. The loss is the number of observations whose symbols differ. A single record identifies a bin and the decoder predicts one sequence for it.

## One transition per observation in each bin

Suppose each timestamp changes symbol at most once inside each bin, with distinct bins allowed to have different transitions. For a bin [l,r] and one interior change at c, predicting the left symbol makes an error on length r−c. Predicting the right symbol makes an error on length c−l. Any other choice misses the whole bin. The midpoint prediction chooses a most frequent symbol and therefore attains the smaller of these two lengths. At an exact midpoint cut either adjacent symbol is optimal. A constant timestamp contributes zero.

Summing over timestamps proves that decoding to the midpoint simultaneously minimizes the expected number of mismatches, even compared with an arbitrary sequence prediction per bin. The minimum integrated loss is the sum, over timestamp transitions, of their distances to the nearest bin edge. Divide by total domain length for the mean. Simultaneous changes at two timestamps contribute twice. Two components changing at one timestamp contribute once. This assumes the record identifies the bin. It does not optimize over different partitions.

## A check that also handles repeated transitions

For each timestamp, assume a symbol cannot recur after it changes. Let a and b be the previous and next change around the midpoint, clipped to the current bin. Use the appropriate endpoint for a tie. The midpoint makes an error on length (a−l)+(r−b). An unrestricted decoder can instead achieve length (r−l) minus the longest constant segment for that timestamp. Summing the latter expression gives a lower bound for any decoder required to output a physically reachable sequence. If the modal choices cannot occur together, that decoder might not attain the bound.

For a single bin [0,1] with three consecutive symbols occupying lengths 0.49, 0.02 and 0.49, the midpoint predicts the shortest segment. It misses on length 0.98. A modal prediction misses on 0.51. Even without repeated transitions, placing several different timestamps' cuts near the same edge can concentrate their misses on a short interval. The mean therefore does not certify a worst-case guarantee.

These are deterministic statements for a specified measure and fixed bins. They do not assert that the single-transition condition holds on any particular simulated surface. Run `python heat-replay/test_midpoint.py` for rational examples and exhaustive sequence checks.

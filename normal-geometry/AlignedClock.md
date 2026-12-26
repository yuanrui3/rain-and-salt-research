# Align the saved countdown with the observation grid

The [interval calculation](ContinuousSaveResults.md) found a smaller continuous error for Clock than Once but a larger set of changed observations, all early. There is a phase explanation and a simple remedy when the future cooling law and the observation grid are both known. This is a post hoc construction for one event.

Write T for seconds until liquid heat reaches zero and D for the fixed subsequent delay to the first nonzero coverage byte. The desired observation is ceil((T+D)/10). The original clock bins start at multiples of w = 0.1 seconds in T. Every interior observation boundary T = 10k − D has the same fractional position in its bin because 10/w is an integer. When this position exceeds one half the bin midpoint is earlier than the boundary. A true crossing just after the boundary is then recorded one tick early. With position below one half the opposite error occurs. Exact boundaries need a separate tie convention.

For this cooling block, D lies strictly between 188.13584 and 188.13585 seconds by direct rational substitution in the [threshold equation](RepeatSavePlan.md). Thus the fractional position lies between 0.6415 and 0.6416. This explains why all clock shifts were early. It also gives a separate check of their total length. Each boundary for k = 19 through 469 lies inside the heat domain and the affected interval in T runs from 10k − D to 10k − 188.1. With F the inverse countdown from the [interval protocol](ContinuousSavePlan.md), the sum of these lengths in heat is

    Σ [F(10k − 188.1) − F(10k − D)].

The rational phase check and an independent evaluation of this sum reproduce the reported fraction to nine decimals.

## Encode the time of coverage

Instead use right-closed bins in T+D. Store the nonnegative integer

    j = ceil((T+D)/w) − ceil(D/w).

If time zero is a sample and every subsequent observation is ten seconds apart, the observation index is exactly ceil((j + ceil(D/w))/100). This follows from ceil(ceil(x)/m) = ceil(x/m) for every positive integer m. Right-closed bins matter even for an exact crossing. No distribution of initial heat is required.

For a continuous estimate subtract D from the bin midpoint and clip the result to [0,Tmax], where Tmax is T at maximum heat. The true T lies in the same bin as the midpoint after adding D. Projection onto the allowed interval cannot increase the error or leave that bin, because the segment from the midpoint to the true value stays inside it. Thus absolute error is at most 0.05 seconds and the observation is unchanged, including both truncated end bins.

For any elapsed time e that is an integer multiple of w and no greater than the true T, subtract e/w from j before decoding. The ceiling translates exactly, so this gives the same record as encoding T−e directly. When operating from the code alone, the precise instant of freezing inside the boundary bin is unknown. A timer for the recorded event can continue independently of the phase. This construction does not supply a phase decision for a physical solver.

## Space and limitations

The largest index is at most ceil(Tmax/w) by subadditivity of the ceiling. Here Tmax is below 4,504 seconds so at most 45,041 levels suffice, within the 45,247 spare liquid codes. The 4,504 bound follows from the [published calculation](RepeatSaveResults.md) and a separate exponential series check in the test.

This saves a prediction conditional on one known cooling law, delay, sampling phase and event. Changes to the forcing or a second material threshold generally require a different argument. All exact claims use real arithmetic. Rounding a near-boundary timestamp in floating point before computing the ceiling can defeat the guarantee.

Run `python normal-geometry/test_aligned_clock.py` for rational ties, clipped end bins, elapsed-time translations and the capacity inequality.

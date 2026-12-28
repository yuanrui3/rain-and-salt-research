# Passing once and staying below one mistake are different goals

In the [binned pulse experiment](PulseClock.md), with 88 save messages and a separately optimized code for every clock, 175 bins first achieve at most one wrong timestamp on average. **765 bins are needed before every larger equal-bin count also passes.** There are 467 failures after the first pass. The worst subsequent mean occurs at 211 bins, about 1.039 errors.

| Bins | Optimal mean mistakes | What happens |
|---:|---:|---|
| 175 | 122499/122500 | First pass |
| 176 | 351/352 | Matches exact pulse time |
| 256 | 16497/16384 | Fails despite more bins |
| 764 | 583713/583696 | Last failure |
| 765 | 28899/28900 | First permanent pass |

Here a mistake means the wrong canonical symbol at one of 541 timestamps. The expectation averages independent uniform threshold and pulse times in a two-millisecond interval. It cannot bound the worst trajectory.

## Why the penalty repeats

Let S be the minimum integer gap cost in the previous derivation. Allow coincident switches. This does not change the optimum because duplicate messages can be ignored. With K switches and B units of length, the end gaps cost twice their squared lengths and each of the K − 1 interior gaps costs its squared length. Start every gap at zero.

The cheapest increments repeat in blocks of 2K. The first block consists of K − 1 units at cost 1, two at cost 2, and K − 1 at cost 3. Every subsequent block adds four to the price of each corresponding unit. This follows directly from the marginal sequences 1,3,5,… inside and 2,6,10,… at each end. It also covers K = 1.

After a complete block, each end gap has grown by one and each interior gap by two. Thus S(B + 2K) = S(B) + 4B + 4K. The integer excess D = K S(B) − B² is periodic. For residue r = B mod 2K put d = min(r, 2K − r). Summing the first block gives

    D = K                   if d = K,
    D = d(K − d)            otherwise.

The mean is therefore

    351/(4K) × (1 + D/B²).

Only multiples of 2K attain the [exact-time optimum](PulseMean.md). This is also clear from the ideal equal-cell centers: each must land on a clock boundary. The excess numerator repeats. The mean itself does not.

## Where the last failure can occur

The maximum D is max(K, floor(K²/4)). At K = 88 this is 1,936. The one-mistake condition becomes B² ≥ 351 D. All B from 825 onward pass even under the worst residue, so checking through 825 suffices to determine the last failure.

The [check](pulse_period.py) compares the closed form with the earlier constructive solution for 3,072 small settings and every tested count through the cutoff at K = 88. A separate integer dynamic program checks the five displayed fractions. The calculation also verifies all residues at K = 1 through 128.

[Plan](PulsePeriodPlan.md) · [Output](pulse-period.txt). These are counts for a synthetic action model. They assume a freshly optimized save code for each clock and no additional information about the initial state.

![For 88 save messages, 175 clock bins first meet the one-mistake target, but counts through 764 can still miss it.](pulse-clock.svg)

[Reproduce the figure](pulse_figure.py). Each plotted count is also checked with the constructive encoder.

[An existing save](PulseFixed.md) fixes the encoder before the clock resolution is known.

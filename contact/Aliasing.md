# Why a slower clock can reveal more interruptions

Consider an invented contact lasting from tick 0 through 359. Load is present except at ticks 18, 27, …, 351. An observer samples every k ticks and sees an interruption only if a sampled hole has sampled load both before and after it.

| Tick spacing k | 8 | 9 | 10 | 16 | 33 | 50 |
|---|---:|---:|---:|---:|---:|---:|
| Starting phases seeing an interruption, out of k | 8 | 0 | 10 | 16 | 11 | 29 |

At spacing 9, one phase samples every hole. It never sees load return because the next sample would be tick 360. Extending contact by just that tick changes the count to one. The other eight phases miss every hole.

## Counting phases on a finite interval

Let every integer tick in [L,H] be loaded except the progression f, f+d, …, l. The observer uses one residue class modulo k. Both d and k are positive integers.

* **When d does not divide k**, the immediate sampled neighbors of a hole cannot be holes. Both must lie in the interval. Let m count holes in [L+k,H−k]. These consecutive holes visit distinct residues until the smallest positive j with k dividing jd, which is k/gcd(k,d). Thus exactly min(m, k/gcd(k,d)) phases see an interruption. For k = 33 the period is 11. For k = 50 the finite window limits the count to 29 even though the period is 50.
* **When d divides k**, take each hole a in [f,min(l,f+k−1)]. Each starts a different sampled run of holes ending at b = a + k floor((l−a)/k). Count this phase exactly when a−k ≥ L and b+k ≤ H. Larger multiples of d can produce several runs on different phases.

Run `python contact/test_aliasing.py` to compare these counts with the [observation reader](sampling.py) across 10,944 parameter combinations and the examples above. The test includes holes touching either boundary and a single hole.

This post hoc calculation explains a mechanism behind the [sampling results](SamplingResults.md). It estimates neither release time nor the frequency of such patterns in gameplay. Irregular gaps and clock jitter fall outside the calculation.

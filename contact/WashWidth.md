# Three bytes suffice for a washed integer history

For a known cap N = 255, **24 bits are necessary and sufficient** for a fixed-width record of one [wash transfer](WashTransfer.md) that must answer every possible initial byte exactly. Histories may contain arbitrarily many clipped unit additions, subtractions and floor halvings. The result concerns the function of the initial state. Recovering the history itself would be a different task.

## Upper bound by enumeration

Count all canonical staircases, even those a history might never produce. There are N+1 constants and N² one-jump records. For each stride p in 1, 2, 4, …, 128 and jump count w from 2 through 1 + floor((N−1)/p), there are N−(w−1)p possible first jumps and N−w+1 possible output floors. Adding their products to the two initial counts gives 12,638,114 records, below 2²⁴.

[The codec](wash_width.py) ranks the blocks in this order, then by first jump and finally by output floor. It stores the rank in three bytes, most significant first. Decoding uses the block offsets and rejects unused codes. This saves three bits against the direct 27-bit layout at the expense of shared lookup data and extra arithmetic. No runtime or package-size gain has been measured.

## Exact count by construction

Distinct canonical staircases differ at some input. Any two such reachable functions sharing a code would give a wrong answer for at least one history.

All constants are reachable by subtracting N then adding the desired floor. For stride one with w ≥ 1 and first jump t, subtract t−1, add N−w, then subtract N−w. Clipping after each operation gives min(w, max(0, x−t+1)). Add the desired floor without exceeding N. These functions and constants total 5,559,936.

For stride two take 2 ≤ w ≤ 127. Build the same zero-floor, stride-one ramp with width 2w−1 and first jump t. Its final jump is t+2(w−1), which fits by the staircase constraint. Add one without clipping since 2w ≤ 254, then halve with floor rounding. The odd ramp levels now produce the desired jumps. Add any allowed output floor. Every addition or subtraction here can use repeated unit steps.

These stride-two records add 3,421,887 functions. The combined 8,981,823 exceed 2²³, so even this subset rules out 23 bits.

For p = 2ᵏ ≥ 4, start with width (w−1)p+1. This width is at most 255 and congruent to 1 modulo 4, hence at most 253. Repeat “add one then floor halve” k times. The first addition fits and the range only shrinks thereafter. On each ramp level r the result is ceil(r/p), giving exactly the prescribed first jump, spacing and count. Again the final floor is free.

This leaves only stride two with 128 jumps, first jump 1 and 128 possible floors. These records are impossible. With no halving all nonconstant ramps have stride one. After the first halving the range spans at most 127 units, and subsequent operations cannot expand that span. Thus exactly 12,638,114 − 128 = **12,637,986** functions are reachable. The codec accepts the 128 extra records as valid mathematical staircases. A decoded record alone does not certify a history.

Run `python contact/test_wash_width.py` to count by first jump, test zero-floor constructions on every input and check round trips at representative floors for every block and first jump. This bound does not constrain variable-length or joint coding, a known starting value, or continuous films.

As a separate small-domain check the test starts from the identity and repeatedly applies the three primitive operations to entire output tables until no new function appears. The sets agree exactly with the construction at caps 3, 7, 15 and 31, with 18, 211, 2,222 and 20,885 functions respectively. These checks cover smaller caps of the form 2ᵇ−1. The proof above establishes the byte result. [Allowing thirds as well as halves](MixedWash.md) raises the requirement to 25 bits. [Sharing washes across sites](SharedWash.md) reduces the joint count.

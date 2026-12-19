# Can a lingering signal identify what persisted?

This is a prospective synthetic diagnostic. Assume an independent contact witness establishes release between seconds 3 and 4. The question is whether the response after release belongs to the surface or to the instrument. The two causes imply different physical states at a storage decision in second 6.

## Fixed experiment

Take one sample per second from 0 through 12. An invented drive u is 80 at 2 and 3 and zero elsewhere. Values are in micrometre equivalents. Initialize both states to zero before sample 0. Update in order

    x[t] = a x[t-1] + (1-a) u[t]
    y[t] = b y[t-1] + (1-b) x[t]

Here x is physical displacement and y the readout. Enumerate every ordered pair of a and b in {0, 1/4, 1/2, 3/4}. This is a finite identification test with known drive and exact rational arithmetic. No noise, fitted parameters or changes to stored state are allowed in the primary runs.

For lag k the impulse weight of the cascade is (1-a)(1-b) times the sum of a^j b^(k-j) from j=0 to k. Reversing the summation index exchanges a and b. Thus the two orders predict identical readouts even with complete sampling, for any input with these initial conditions. A second drive through both stages cannot resolve this symmetry. Verify the formula directly at every visit.

## Comparisons fixed before scoring

Group the 16 cases by identical observation vectors for each of three policies

1. All exact readings.
2. All readings rounded to the nearest micrometre, ties upward.
3. Rounded readings only at 0, 1, 6, 9 and 12. Advance both states through missing visits.

Repeat each with an independent readout calibration appended to the vector. After a separate zero reset, apply 80 directly at the input of the second stage for one sample and record its immediate output 80(1-b). Assume b transfers without drift. This bypass is a positive control.

Report class count and numbers of cases belonging to a class with more than one physical rate, more than one resolved status at second 6, or more than one physical loss outcome. Compute truth on the full x sequence. As in the [contact fixture](Witness.md), magnitude strictly above 10 is resolved. Bracket loss between the last resolved visit and its successor only if at least three quiet visits follow through the end. Distinguish never resolved from right censoring. Verify by a reverse scan. For both dense policies count cases where taking the readout literally changes status or loss. Do not treat absent visits as quiet. Counts describe a grid, never population probabilities.

As a skip control compare sampling the full run with advancing both states by the closed response to the two pulses. Separately erase only y immediately before second 6 and count changed exact readings at 6 and changed readout status at 6, keeping x intact.

## Decision

Reject the implementation if recursion, convolution, transposition, skip or loss checks disagree. The proposed ambiguity matters for an endpoint only if a shared record admits different values of that endpoint. Show the first such exact status pair in ascending rate order if one exists. Claim calibration suffices for an endpoint only for policies with zero remaining ambiguous cases for it. No inference about an actual instrument, soil, engine, or learned shading model follows from the chosen rates or threshold.

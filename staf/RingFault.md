# Where the error occurs matters more than the number of codes it changes

A corrupted lamp can change all 16 readings taken under that lamp. In the synthetic weather-order comparison every training surface still separated the two orders after one such fault, even with the lamp identity hidden. A single corrupted site changes only four or five readings, yet it can destroy separation on **four of the 16 surfaces**.

We [specified the fault models](RingFaultPlan.md) after inspecting the earlier [attainable-code results](RingBoxDecode.md). Each order permits either material and any of three update schedules. At unit gain, each brightness may vary independently by 1% before linear byte rounding. On top of this variation we allow arbitrary replacement of entire groups. A known erasure removes the same group under both explanations. For an unknown corruption each explanation can blame a different group.

| Group | Range of minimum erasures across surfaces | Surfaces safe after one known erasure | Surfaces safe after one unknown corruption |
|---|---:|---:|---:|
| One reading | 3–13 | 16 | 16 |
| All readings at one site | 1–6 | 15 | 12 |
| All readings under one lamp | 3–4 | 16 | 16 |

The table holds for both lamp designs. Adding the overhead lamp changed none of the pairwise distances. Every distance could only increase or stay fixed, and the [histograms](ring-fault.txt) were identical. That lamp can still affect a [decoder that uses template centers](RingDecode.md).

## Why two sites can be insufficient

Fix one candidate per order. Count the groups in which at least one coordinate has disjoint attainable code intervals. Call the count d. Every such group must be erased or corrupted by at least one explanation. For common erasures the minimum is d. For hidden faults with a separate budget per explanation the minimum budget is d/2 rounded up.

To attain that bound, split the d groups as evenly as possible. In one part copy a valid reading vector for the first explanation and in the other copy one for the second. Everywhere else choose a common code in each coordinate. Independence within the original intervals makes this a single observation that both explanations can produce under the hidden-fault budget. Take the smallest distance across all 36 opposing pairs on a surface to obtain its guarantee.

Surface 9 has a pair differing at just one site. Surfaces 7, 8 and 14 each need two erasures but can still become ambiguous with one unknown faulty site. The calculation does not say which sites a real tracker would lose or how often.

The [check](ring_fault.py) enumerates attainable byte codes using half-open cells, verifies a common vector at every claimed corruption threshold and checks small panels exhaustively. The report lists the earliest minimizing pair per surface, with candidate index twice the zero-based schedule index plus zero for reference or one for neural. Histograms count 576 opposing pairs per design. The same training surfaces and histories recur throughout. This is an information bound for registered synthetic panels and assumes no model outside the candidate bank.

[Shuffling entire rows](RingMatching.md) preserves their values. Can that alone hide the weather order?

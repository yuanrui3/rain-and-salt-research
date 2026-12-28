# One bit of advance notice saves 205 record bits

A reader wants the final depth and one intermediate depth just before a dose. With 64 candidate visits, announcing **odd or even** before the skip reduces the exact record from 1,457 to 1,252 bits. Announcing first or second half leaves 1,255 bits. Both announcements halve the candidate count. Alternating visits divide the history into more evenly sized segments.

This uses the [fixed visit model](MarkedVisits.md) with integer cap 255, unrestricted weather chunks and full signed doses. The encoder knows only the hint about the eventual request. The decoder receives the starting depth, all doses and the full visit index. The hint is a fixed function of the index alone, known to both parties. Use zero-based indices 0 through 63 for the partitions.

| Hint bits | Candidates per group | Lower bound | Low bits | High bits | Low bits plus hint |
|---:|---:|---:|---:|---:|---:|
| 0 | 64 | 1,457 | 1,457 | 1,457 | 1,457 |
| 1 | 32 | 1,252 | 1,252 | 1,255 | 1,253 |
| 2 | 16 | 1,152 | 1,152 | 1,154 | 1,154 |
| 3 | 8 | 1,103 | 1,103 | 1,103 | 1,106 |
| 4 | 4 | 1,078 | 1,078 | 1,078 | 1,082 |
| 5 | 2 | 1,065 | 1,065 | 1,066 | 1,070 |
| 6 | 1 | 1,059 | 1,059 | 1,059 | 1,065 |

## Why no other partition can beat these widths

With b hint bits, some class contains at least m = 64 / 2^b visits. Fix any m of them. Two histories that differ at any one of these visits under any common query must be distinguishable within the class. The same holds for final depth. Thus the record must have at least the minimum fixed-set width over all placements of m visits, even if the partition is unbalanced. The bound uses the [product of segment counts](MarkedVisits.md), rounded only after multiplication.

Conversely, give each hint class its own fixed-set index. The decoder can recover every candidate answer and return just the requested one. Taking the maximum width over classes suffices because codewords may be reused between classes. Revealing the b least significant bits selects every 2^b-th visit. Its maximum width meets the lower bound in all seven rows. Revealing the most significant bits selects contiguous groups. The comparison is for integer widths, without claiming that the exact products coincide.

The last column charges a separate fixed-width transmission of the hint. For one hint bit this leaves a net saving of 204 bits. In a game, this requires knowing something about the return point in advance. If the player remains free to choose any visit after encoding, the first row still applies. The counts concern one constructed scalar and omit tables, computation and any cost of predicting or arranging a visit.

[Plan](VisitHintPlan.md) · [Counts](visit-hint.txt) · [Calculation](visit_hint.py) · [Independent width counts, partition checks and small exhaustive tests](test_visit_hint.py)

## Where the rule breaks

Parity can lose even with full signed doses. In a separate exploratory check at cap 1 with four visits, there are three ordinary maps per chunk and 243 five-chunk histories. The contiguous split needs 63 distinct records in its larger class, which fits in six bits. Parity needs 75 and therefore seven bits. The byte result depends on the parameters.

The [direct check](visit_hint_oracle.py) builds all response tables from clipped unit weather steps, then tries every binary assignment of four visits. Each [row](visit-hint-oracle.txt) lists cap, dose limit, histories, minimum worst-class count, parity count and contiguous count. With cap 2 and unit doses the check also finds that even observing every visit fails to identify all five maps. A restricted dose cannot always reach every input of the next segment.

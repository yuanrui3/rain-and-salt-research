# The same optimum can share six storm IDs or all 82

The [allocation test](ClipAllocation.md) selected exactly the same 82 storms for opposite timing under two readouts. That complete overlap depended on how we ordered ties. Equally optimal assignments can share as few as **six** storms. This range holds for both maximizing and minimizing the difference between methods.

## How many choices were fixed?

| Objective | Readout | Must select | Tied at cutoff | Cannot select | Needed from tied group |
|---|---|---:|---:|---:|---:|
| Maximize | Linear | 6 | 152 | 6 | 76 |
| Maximize | Gain 64 | 5 | 153 | 6 | 77 |
| Minimize | Linear | 6 | 152 | 6 | 76 |
| Minimize | Gain 64 | 6 | 153 | 5 | 76 |

The selection assigns mismatch probability one to 82 storms and zero to the others. The average stays at one half. For maximization, order storms by the change in the higher-minus-lower difference when the two histories use opposite update times. The 82nd largest value sets the cutoff. Higher values are required. Equal values can fill the remaining slots in any order. For minimization negate all changes.

## Bounding overlap

First select a valid set X for linear light. In the other readout let G be the required set and U the tied group. The largest possible overlap with X is

    |X ∩ G| + min(82 − |G|, |X ∩ U|).

Adding a required member increases the first term by one. Adding an optional member increases the second by at most one. Thus we can maximize overlap by filling the optional slots in X with members of G first, then U and finally any remaining candidates. In the other readout fill tied slots from X first.

The complement of an optimal 82-member set minimizes the same score because the population has exactly 164 members. To minimize overlap, maximize overlap with the other readout’s complement and subtract the result from 82.

The [calculation](clip_overlap.py) constructs both extremes and checks their exact objective values. We also enumerated all balanced selections for every pair of four-element lists over three levels and six-element lists over two levels. The [output](clip-overlap.txt) uses 0 for linear light and 1 for gain 64. Run `python -B penalties/clip_overlap.py`.

[Plan](ClipOverlapPlan.md). The objective values were stable under changes to the tie rule. The identities of many selected storms were not.

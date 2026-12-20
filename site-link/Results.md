# The same readings can hide different recovery times

The deepest of three contact marks crossed the resolution threshold at tick 2 in one history and tick 3 in another. **Both histories gave exactly the same set of depths at every visit.** Keeping the position labels would have distinguished them.

[Design published before enumeration](https://github.com/yuanrui3/rain-and-salt-research/blob/9c89324f814ac9623963f2c9b73dd2728196eac7/site-link/Plan.md) · [Full counts and example histories](results.txt)

## Where the difference disappears

Each triple lists the responses at sites A, B and C. They start at 3, 2 and 1 arbitrary units immediately after release. Each response stays put or falls by one per tick. A site is resolved while its response exceeds one.

| Tick | First history | Second history | Sorted readings in both |
|---:|---|---|---|
| 0 | 3, 2, 1 | 3, 2, 1 | 1, 2, 3 |
| 1 | 2, 2, 0 | 2, 2, 0 | 0, 2, 2 |
| 2 | **1**, 2, 0 | **2**, 1, 0 | 0, 1, 2 |
| 3 | 0, 1, 0 | 1, 0, 0 | 0, 0, 1 |
| 4 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 |

A and B tie at tick 1. At the next visit one response falls to one and the other stays at two. Without a link to the previous positions, either could be A. Identifying A at tick 2 resolves this example but leaves other cases ambiguous.

## All trajectories

We enumerated 825 distinct labelled histories. A record is the information retained from one history. It is ambiguous for crossing time when two or more compatible histories disagree about the first tick at or below one, including the possibility of still being above one at tick 4. For the separate status check, we ask only whether A is above one at tick 3.

| Information retained | Distinct records | Ambiguous crossing records | Histories with ambiguous crossing | Histories with ambiguous status at tick 3 | Most possible crossing codes |
|---|---:|---:|---:|---:|---:|
| Site labels at every visit | 825 | 0 | 0 | 0 | 1 |
| Sorted readings at every visit | 505 | 94 | 230 | 140 | 2 |
| Sorted readings plus A at tick 2 | 548 | 51 | 110 | 80 | 2 |
| Sum at every visit | 144 | 91 | 748 | 562 | 4 |
| Sorted readings at ticks 2 and 4 | 78 | 26 | 501 | 430 | 3 |

With all the readings but no links, 230 histories leave the crossing ambiguous. Keeping A's identity once reduces this count to 110. Keeping only the sum, equivalent to knowing the exact mean, leaves 748 ambiguous. The number of records changes with the observation rule, so fewer ambiguous records can correspond to more ambiguous histories. These are counts in an invented finite system. They do not estimate how often tracks fade in the field.

## Why site identity matters

There is a simple explanation specific to the one-unit rule. Count how many sites are at or above each integer level j before and after a step. The decrease in that count is exactly the number falling from j to j−1, since no site can skip a level or rise. Subtraction from the original count at j gives the number staying there. Thus consecutive complete multisets determine **how many** sites make every transition. If A shares its level with other sites and some stay while others fall, the counts alone cannot tell which transition A takes. This observation follows from the model assumptions. It does not extend directly to missed ticks.

A registered measurement separates two questions. Did the surface as a whole recover, and did the mark at a particular location recover? A model might reproduce every distribution of depths while moving the surviving effect to the wrong site. For a contact comparison, retain the matched position identifiers and a separate release witness across the skip. When the link is uncertain, report the compatible crossing times instead of treating depth rank as identity.

The calculation assumes an exact reference, a known release, monotone decay and a fixed bound on change per tick. It deliberately sets aside [instrument lag](../contact/Recovery.md), [occluded visits](../contact/Intervals.md), lighting and physical rebound. There are no field observations in these counts. They do not show that any model or renderer makes this error.

[How much registration uncertainty can the material comparison tolerate?](../shift/Results.md) The paired study keeps the grid and allows a bounded displacement of the measured field.

## Verification

Run from the repository root.

```sh
python -B site-link/records.py
python -B site-link/measure.py
python -B site-link/audit.py
python -B site-link/test_tables.py
```

The [enumerator](measure.py) chooses the ticks at which each site loses a unit. There are 15 choices for A, 11 for B and 5 for C. A [second method](records.py) tracks only feasible current states and crossing times. A third follows the slots of A through all supported one-to-one matchings for the two full sorted schedules. A further check uses the level counts above. All methods agree on every applicable record. The [independent audit](audit.py) enumerates successive states with clipping at zero, reconstructs all counts and checks both witnesses. Scaling the unit and exchanging the other two site labels preserve the groupings and decisions.

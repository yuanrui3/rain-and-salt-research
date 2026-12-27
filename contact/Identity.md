# Knowing where a reading came from

On one synthetic surface, the same six sites over the same two downward steps distinguished **33 shifts with site labels, 31 with anonymous tracks and 23 with separate snapshots**. Following a site helps even if we cannot name it.

The [design](IdentityPlan.md) fixes sites 0, 1, 4, 7, 11 and 13 from the [earlier comparison](PanelTransfer.md). Each reading is a signed difference between two rounded roughness codes at the same site. We remove information only after pairing the two histories correctly. Labels retain site identities. Tracks retain the sequence from each site but conceal its identity. Snapshots retain only the distribution of the six readings at each visit, with multiplicities.

## Two examples on surface 100

Each string lists contrasts in site order. Read down a column to follow one shift from offset zero through −1 and −2.

| Offset | Shift −3 | Shift +6 | Shift −16 | Shift +4 |
|---|---|---|---|---|
| 0 | 100010 | 001010 | 101010 | 001011 |
| −1 | 011001 | 110100 | 010100 | 011000 |
| −2 | 100110 | 001011 | 011011 | 110110 |

The first two shifts give the same collection of tracks. Site 0 alone separates them at the initial visit if we know its identity. The last two shifts both give three, two and four ones. Yet only +4 has a site that reads one at both of the first two visits. That fact survives the loss of site names.

## How far must a path extend?

Each entry gives the **fewest distinct classes at span two / smallest span guaranteeing all 33**. Span is the difference between the highest and lowest visited offsets. We include every path of up to 16 ticks moving at most one unit per tick. For five sites, we take the worst case over one known site missing throughout.

| Phase | Sites | Labels | Tracks | Snapshots |
|---|---:|---:|---:|---:|
| 100 | 6 | 33 / 1 | 31 / 3 | 23 / 9 |
| 100 | 5 | 33 / 2 | 23 / 5 | 18 / 12 |
| 101 | 6 | 32 / 3 | 21 / 6 | 19 / 6 |
| 101 | 5 | 23 / 8 | 16 / 11 | 14 / 11 |
| 102 | 6 | 33 / 2 | 27 / 5 | 22 / 6 |
| 102 | 5 | 27 / 5 | 19 / 5 | 15 / 8 |
| 103 | 6 | 31 / 3 | 26 / 5 | 23 / 10 |
| 103 | 5 | 25 / 7 | 21 / 7 | 16 / 13 |

A known walk visits every offset between its extremes. Repeating an offset repeats the exact observation. We can therefore group walks by interval. For each interval, a track is a sequence in increasing offset order. Sorting the tracks together preserves correspondence. Sorting the readings separately at each offset removes it.

The [calculation](identity.py) and [independent check](test_identity.py) agreed on all 9,072 partitions across 108 intervals, four phases, seven visibility choices and three readouts. At fixed visibility, forgetting labels or correspondence never separated a previously indistinguishable pair. [Changing the visible set](Omission.md) has a different effect. These exact synthetic tables cannot predict camera tracking accuracy.

Run `python3 contact/test_identity.py` from the repository root.

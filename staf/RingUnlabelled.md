# When is a surface label worth more than extra readings?

We compared each history starting with the cold, humid interval against every candidate with the opposite weather order, including those from different training surfaces. The [two selected readings](RingRanks.md) then admitted 68 ambiguous pairs out of 9,216. A single bit specifying a group of surfaces resolved all 68. It must come from a source that already knows the surface group.

| Stored record | Ambiguous pairs | Ordered surface pairs | Minimum labels | Bits with label | Bytes after padding |
|---|---:|---:|---:|---:|---:|
| Two selected ranks | 68 | 8 | 2 | 17 | 3 |
| Two brightest under each side lamp | 12 | 2 | 2 | 65 | 9 |
| All sorted side readings | 12 | 2 | 2 | 513 | 65 |
| All registered side readings | 0 | 0 | 1 | 512 | 64 |

The overhead lamp changed no overlap counts for the last three rows. It added 2, 16 and 16 bytes respectively. All 576 same-surface controls still separated. Each pair count refers to possible equality under independent bounded errors, not the frequency of confusion.

For each record we drew an edge between surfaces when some opposing candidates could match in either direction. A usable assignment must give the endpoints different labels. For the two-byte record, the surfaces numbered 0, 2, 6, 7, 10, 11, 12 and 15 can share one label, with the rest sharing the other. Surfaces 0 and 8 must differ, so one group cannot suffice. The label is defined independently of the actual weather order. It is tailored to this inspected collection.

The [calculation](ring_unlabelled.py) checks interval intersections by intersecting bit sets of candidate identities per attainable code. It also enumerates the two-byte observations directly and verifies the group assignments. The [report](ring-unlabelled.txt) gives both designs and first failures. The [plan](RingUnlabelledPlan.md) assumes unit gain and excludes storage for shared tables and models. A [registered alternative](RingPixels.md) removes the need for the group label.

# When one uncertain reference changes the conclusion

In an invented sequence with measured differences −2, 2, 0, 0, 0 and resolution one, separate offsets in [−1,1] allow every visit to be quiet. The first visit needs an offset of +1 and the second needs −1. A single reference cannot satisfy both. On the [planned clock](Offset.md) loss remains possible in either (0,1] or (1,4]. The possibility of no resolved visit disappears.

## Exact test

[Scan backwards](offset.py) with the closed interval [a,c] of offsets that allow the whole later record to be quiet. Initially every allowed offset works. A visit [l,u] can be the last resolved visit exactly when l+a < −τ or u+c > τ. Earlier visits can take any state. To continue, intersect [a,c] with [−τ−u, τ−l], the offsets permitting quiet here. Stop on an empty intersection. A missing visit permits either state and leaves the interval unchanged. Surviving the entire scan permits an all-quiet record. Keeping singleton intersections matters. At resolution one the two points −1 and +1 can both be quiet only at zero shift.

[Verification](test_offset.py) partitions the offset range at every threshold crossing. Within each open region every visit permits the same states, so testing one exact midpoint there and every boundary separately covers the continuum. This checks feasibility independently while reusing the tested [schedule rule](Intervals.md).

Across 9,330 strings with offset in [−1,1], sharing the offset strictly narrowed the set of decisions in 5,336 cases and tied in 3,994. All 9,330 fixed-zero cases tied. Both methods agreed with the expected inclusion and the shared scan matched enumeration throughout. See the [report](offset.txt) or run `python contact/test_offset.py` from the repository root. These are exhaustive design counts. They imply no prevalence in nature, no measured alignment accuracy and no correction for a reference that drifts over time.

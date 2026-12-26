# How many sampled timestamps must change?

The [protocol](RadiusPlan.md) allows 45,247 forecast records and counts a timestamp once if either input differs. The packing bounds every decoder from below. The cover uses reachable sequences and supplies an upper bound on the number of records needed.

| Trace | Sequences | Multi-time boundaries | Radius | Packing | Reachable cover |
|---|---:|---:|---:|---:|---:|---:|
| Raw | 95,333 | 0 | 0 | 95,333 | 95,333 |
| Raw | 95,333 | 0 | 1 | 31,778 | 31,778 |
| Raw | 95,333 | 0 | 2 | 19,067 | 19,067 |
| Grouped | 86,748 | 0 | 0 | 86,748 | 86,748 |
| Grouped | 86,748 | 0 | 1 | 28,916 | 28,916 |
| Grouped | 86,748 | 0 | 2 | 17,350 | 17,350 |

Raw sequences have optimal worst-case radius 1.
The first reachable cover that fits has radius 1.

Grouped sequences have optimal worst-case radius 1.
The first reachable cover that fits has radius 1.

This is a count over 721 sampled times with known future cooling. It does not bound the size or visibility of a mismatch, account for codebook storage, or handle a new forecast. Run `python normal-geometry/radius_score.py`.

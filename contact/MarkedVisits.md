# What does it cost to stop partway through a skip?

The [sequence record](MarkedSequence.md) returns only the final depth. Suppose a reader also needs the depth immediately before selected actions. At cap 255 with 64 possible actions the cost rises from **1,053 bits** for the last answer to **1,457 bits** if any intermediate answer can be requested.

| Required intermediate visits | Minimum bits | Evenly spaced bits | Maximum bits |
|---:|---:|---:|---:|
| 0 | 1,053 | 1,053 | 1,053 |
| 1 | 1,059 | 1,059 | 1,059 |
| 2 | 1,065 | 1,065 | 1,066 |
| 4 | 1,078 | 1,078 | 1,078 |
| 8 | 1,103 | 1,103 | 1,103 |
| 16 | 1,152 | 1,152 | 1,154 |
| 32 | 1,252 | 1,252 | 1,255 |
| 64 | 1,457 | 1,457 | 1,457 |

Spacing counts ordinary weather chunks, with lengths differing by at most one in the middle column. This is a constructed query model with the schedule known when encoding. It does not assign elapsed times to chunks.

## Why the count factors

A visit splits two neighboring chunks just before the dose between them. For a segment of m chunks let C(m) be its response count with m−1 internal doses. Store one final-response index for each segment. Apply the boundary dose to the preceding segment's result before passing that depth to the next segment. Every combination of indices is attainable because the weather chunks are unrestricted.

Conversely, the complete response to all queries recovers each segment. For the first segment just vary the initial depth and its internal doses. For a later segment, fix all preceding inputs at zero and read the depth y at the preceding visit. To start the segment at any x, choose the boundary dose x−y. This is always legal, even when the preceding response is constant. Now vary the segment's internal doses and read the result at its end. This recovers its entire response table.

The exact count is therefore the product of C(m) over segments. Take the ceiling of the logarithm only after multiplying. A request for any one visit chosen after encoding forces the same distinctions as all visits together. Every segment then has one chunk and the full independent-transfer cost returns.

## Placement

For a fixed chunk count and number of segments, try every valid first length. Multiply its count by the optimum for the remainder and retain the best product, resolving ties by the earliest length sequence. For one visit the smallest product uses lengths 2 and 63 and the largest uses 1 and 64. Rounding makes both 1,059 bits. Even spacing matched the minimum bit width for each reported visit count, without always minimizing the product.

[Plan](MarkedVisitsPlan.md) · [Integer optimization](marked_visits.py) · [Exhaustive checks and segment recovery](test_marked_visits.py) · [Exact products and placements](marked-visits.txt). Each bits row gives visits, minimum, balanced and maximum widths. The following two rows give the product and a list of segment lengths.

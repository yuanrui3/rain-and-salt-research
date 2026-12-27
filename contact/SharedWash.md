# Shared washes constrain a tile even when wetting differs

Suppose every site in a tile undergoes the same ordered washes, with separate clipped gains and losses between them. A record must answer for every possible initial depth at every labeled site. At cap 255, 64 sites require **1,435 bits** under this assumption, versus **1,551 bits** when sites have independent wash histories. Rounding each independent site up to 25 bits would take 1,600 bits. Of the apparent 165-bit gain, 49 bits come from joint coding alone.

## The common sequence

For cap N ≥ 3, fix the exact sequence of floor divisions by two or three. Write p for their product and q for the first divisor. Use p = q = 1 for an empty sequence. A function with w ≥ 2 jumps must have stride p and satisfy

    (w−1)p + q ≤ N.

The [first-division bound and construction](MixedWash.md) apply with q first, even if another factor is smaller. The cap has room for the first ceiling division by the inequality. Each later factor exceeds q by at most one, and the remaining product has already dropped by at least one. This permits all subsequent ceiling steps in the prescribed order.

Every constant is possible by starting at zero and applying a final shift. Every one-jump response is possible by clipping to a unit ramp before washing and adding the divisor minus one before each division. This preserves zero and one. Independent site shifts allow these constructions simultaneously. A model with identical wetting at all sites could impose additional restrictions.

## Unknown common sequence

There are B = N+1+N² common functions with at most one jump. For a given product p, let S(p) count the additional functions with at least two jumps. The smallest available first divisor admits every shape admitted by any other order of that product. Its sequence can therefore serve all sites at once. Different products intersect only on tiles made entirely of common functions, because a single multi-jump site reveals its stride. The number of response vectors at M labeled sites is exactly

    B^M + sum over p of ((B + S(p))^M − B^M).

Only products with S(p) positive contribute. At cap 255 there are 27 such products including the empty product. A simple alternative uses five bits for the product or a common-only mode and 23 bits per site for the largest class.

| Sites | Exact shared bits | Independent joint bits | Separate records in bits | Explicit label and records in bits | Shared bytes after padding |
|---:|---:|---:|---:|---:|---:|
| 1 | 25 | 25 | 25 | 28 | 4 |
| 2 | 46 | 49 | 50 | 51 | 6 |
| 4 | 90 | 97 | 100 | 97 | 12 |
| 8 | 180 | 194 | 200 | 189 | 23 |
| 16 | 359 | 388 | 400 | 373 | 45 |
| 64 | 1,435 | 1,551 | 1,600 | 1,477 | 180 |

The [counting protocol](SharedWashPlan.md) includes an [independent check](test_shared_wash.py) of 310 literal response sets, five unions of paired sets and 4,634 boundary constructions across 113 ordered words at cap 255. See the [counter](shared_wash.py) and [class sizes](shared-wash.txt).

## A code attaining the count

First list all common-only tiles. For each product in increasing order, group the remaining tiles by the first site with at least two jumps. For zero-based position i the block contains

    B^i S(p) (B + S(p))^(M−1−i)

tiles. These are the independent choices at the preceding, distinguished and following sites. Rank within each block in mixed radix, ordering each site's permitted responses by jump count, first jump and floor. Adding the sizes of earlier blocks gives contiguous integers. Decoding reverses these operations and rejects ranks outside the union.

The [rank protocol](SharedRankPlan.md), [codec](shared_rank.py), [tests](test_shared_rank.py) and [block totals](shared-rank.txt) cover every paired rank at caps 3–7 and block boundaries, midpoints and random samples for the byte-cap table. The 64-site implementation uses 1,729 blocks. Shared directories, arbitrary-precision arithmetic and access costs are outside these payload counts. A changed or skipped wash at just one site can invalidate the shared assumption. [Allowing one exception](LocalWash.md) costs seven additional bits at 64 sites. These are exact integer-law results, without measurements of game storage or physical accuracy.

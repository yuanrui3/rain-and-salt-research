# How much pressure history must survive a change of material?

Suppose we have recorded a prescribed pressure sequence. After a time skip we want to ask how much permanent indentation it would leave for a material with a different yield threshold. One accumulated depth is generally insufficient. For example, pressures (8, 4, 2, 2) and (8, 3, 3, 2) have the same sum and maximum. Both give excess 4 at threshold 4. At threshold 3 they give 6 and 5.

This is an algebraic extension of the [prescribed pressure examples](PressureBounds.md). A real change of material can change the forces themselves. We hold them fixed, omit recovery and allow only one threshold shared by every tick. We have not discretized the pilot logs.

## What an archive answers

Let n ticks have integer pressures x in 0 through P. A zero contributes nothing. In units that absorb the tick duration and plastic coefficient, the final depth at threshold t is

    Y(t) = min(C, Σ max(0, x − t)).

The positive integer C is a cap. We count distinct response functions. Two histories can share a code precisely when they give identical answers for every allowed threshold. An alphabet of K responses needs ceil(log₂ K) bits in a fixed-width code, assuming n, P, C and the query convention are known. All results below are exact for this model.

| Cap C | Integer thresholds, responses | Bits | Real thresholds, responses | Bits |
| --- | ---: | ---: | ---: | ---: |
| 1 | 256 | 8 | 8,161 | 13 |
| 16 | 171,489 | 18 | 4,560,895 | 23 |
| 48 | 187,327,047 | 28 | 3,695,032,088 | 32 |
| 49 | 222,832,309 | 28 | 4,356,733,701 | 33 |
| 64 | 2,503,522,559 | 32 | 43,054,505,590 | 36 |
| 67 | 3,919,605,065 | 32 | 65,764,809,972 | 36 |
| 68 | 4,540,978,743 | 33 | 75,571,969,913 | 37 |

The table uses 32 ticks of byte pressures. Four bytes suffice up to cap 67 for integer thresholds and only up to cap 48 for real thresholds. The counts cannot decrease as the cap rises because clipping a second time recovers the smaller-cap answers. These small caps illustrate the effect of clipping. With the earlier example's 0.025 µm units, a 2 mm cap is 80,000 units. Even 32 maximal byte readings sum to only 8,160. The cap cannot help there. Both conventions then need **142 bits** compared with 256 bits for the ordered sequence. The archive loses chronology. It cannot recover the times of individual impacts.

## Counting integer responses

Let m be the first integer threshold with Y(m) below C and set d = Y(m). Such an m exists because Y(P) = 0. The entries through m−1 all equal C. From m onward the curve is unclipped. Adjacent differences Y(t)−Y(t+1) count pressures strictly above t. Hence this suffix determines exactly the multiset of positive differences x−m for x above m.

These differences partition d into at most n parts bounded by P−m. Conversely, each such partition supplies a distinct suffix. For m = 0 fill the remaining slots with zero. For m > 0 we also need the preceding threshold to reach C. Filling every spare slot with m gives the largest possible preceding value before clipping, d+n. Thus d+n ≥ C is necessary and sufficient.

The [integer codec](yield_archive.py) enumerates m and d with these restrictions. It ranks partitions by splitting on whether a largest allowed part occurs. Removing one such part reduces the sum and the number of available slots. The reverse steps recover one consistent sequence. When clipping is impossible, the histogram alone has exactly the binomial number of choices (n+P choose n). The codec then ranks sorted values by their strictly increasing positions after adding the zero-based index.

Two adjacent windows can be merged using only their codes and lengths. Decode representatives, concatenate and rank again. For any threshold the resulting answer is min(C, Y₁ + Y₂) because all contributions are nonnegative. This argument fails with recovery or with a change of threshold partway through the sequence.

## Fractional thresholds can reveal one more count

Take C = 3 and histories (2, 1, 1) and (2, 1, 0). Both give (3, 1, 0) at thresholds 0, 1 and 2. At 1/2 the answers are 2.5 and 2. The only ambiguous segment is the one immediately before m. If m > 0, let h be the number of parts of the suffix partition and k the number of pressures at least m. Then

    Y(m−u) = min(C, d + ku) for 0 ≤ u ≤ 1.
    max(h, C−d) ≤ k ≤ n.

Every such integer k is feasible. Use k−h copies of m and fill the other unused slots with zero. Different k give different slopes sufficiently close to m. Thus weight each partition by n−max(h,C−d)+1 for m > 0 and by one for m = 0. The [real-threshold calculation](yield_real.py) counts partitions with h positive parts by subtracting one from each part. A second enumeration gives a [rank and inverse for real thresholds](yield_codec.py). For fixed m and k, partition d into at most k positive parts bounded by P−m, filling unused slots with zero excess. Add m to these k slots and fill the other n−k pressures with zero. This reaches the cap at m−1 exactly when d+k ≥ C. For m = 0 set k = n and omit the cap test. Ranking these disjoint groups and then the partition gives a dense integer code. The same concatenation rule merges windows. The [checks](test_yield_codec.py) compare ranks against exact clipping locations and test every split of a 32-tick window.

### From ranks to bytes

For 32 windows of 32 byte pressures each, the original sequence occupies 1,024 bytes. With real thresholds and C = 64 the rank stream uses 144 bytes. At the larger cap of 80,000 it uses 568. The [packer](yield_codec.py) writes ranks least-significant bit first and pads the end once. A reader can locate a window by multiplying its index by the bit width. These examples assume the dimensions and cap are known. The decoded pressures can differ from the originals while preserving their final response curves. They say nothing about typical file sizes after general compression.

## Uniform or adaptive sampling

![Two histories coincide at both ends and halfway. The extra reading at two thirds separates them.](yield.svg)

For the illustrated histories the first unsaturated integer threshold is one. A half-step cannot distinguish two from three contributing ticks. A one-third step below that integer can.

When n ≥ 2 and P ≥ 1, define R = max(1, C−(n−1)(P−1)). The smallest number of equal subdivisions per unit threshold that guarantees recovery of every real response curve is

    q = floor((n−1)/R) + 1.

For n below two or P zero, integer samples suffice. Otherwise ambiguity requires m ≥ 1 and h ≤ n−1, so d ≤ (n−1)(P−1) and C−d ≥ R. At distance 1/q before m, every slope up to n−1 gives a strictly unclipped value. The remaining slope n gives a larger value even if clipped. Thus this grid distinguishes every slope.

For any smaller positive q, put m = 1 and d = min(C−1,(n−1)(P−1)). Distribute d among n−1 slots of capacity P−1 and add one to each. Append either zero or one. The slopes n−1 and n differ but both curves clip at the nearest grid point before one because (n−1)/q ≥ C−d. They agree on the entire grid and differ arbitrarily close to one.

For the seven caps in the table this worst-case grid needs 32 subdivisions, or 8,161 samples including endpoints. With adaptive access, take the 256 integer samples and, if needed, just **one extra query at m−1/n**. Its value determines k exactly. This is a statement about exact readings without noise or rounding. It does not make 257 queries a general minimum. With [nearest-integer readings](YieldPrecision.md), five extra queries suffice in the 32-tick example and can be necessary.

## Checks and limits

[Integer checks](test_yield_archive.py) compare ranks against direct accumulation, independently count histograms, and merge windows across every split of 32 ticks. [Fractional checks](test_yield_real.py) construct exact clipping locations, enumerate small domains and check fractional queries. The reference implementations use arbitrary precision and cached counts. The bit totals exclude those tables, format metadata and runtime costs. No claim about game compression or measured soil properties follows.

# One reading can carry the whole distinction

Suppose each stored reading can come from any of the five times, even if another reading under the same lamp came from a different instant. Every one of the 18 seven-byte designs still separated all 9,216 candidate pairs. The [six-byte record](RankSweep.md) still allowed 88 matches.

The margin can be small. In the first seven-byte design **4,862 of 9,216 pairs** relied on just one separating coordinate. For candidate 0 on surface 0 in each history, position 53 (site 13 under lamp 1) can take codes 61–62 in AB and 63–64 in BA. The closest possible codes differ by one. This is enough for exact separation under our specified reading errors. It leaves no spare integer between those intervals.

For each coordinate we took the union of attainable code sets over the five times. There were no missing integers between the smallest and largest codes. This equality between a union and its enclosing interval was checked on the example, without assuming that it holds for arbitrary sensors.

Given intervals [a,b] and [c,d], the signed separation is max(c−b,a−d). For each pair take the largest value over retained coordinates. A positive value proves that no observation is possible under both explanations. A nonpositive value allows a common observation here because times and measurement errors may vary independently between coordinates.

The [implementation](rank_envelope.py) checks direct intersection against all time combinations and verifies the earlier lamp constraints. The [report](rank-envelope.txt) gives the minimum margin for every design under the [finite plan](RankEnvelopePlan.md). A [continuous extension](RankContinuum.md) checks whether the bounds can change between readings.

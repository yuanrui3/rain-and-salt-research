# Matching update times hid ten changes in the error ranking

With matched timing the two fitted predictors traded places **once** as exposure gain rose from 1/16 to 64. With independent timing they traded places **eleven times**. Opposite timing gave eight crossings. We reused the same predictions, analytic targets and 15° ring throughout. Only the readout ceiling and the way the histories were paired changed.

![Higher weight wins in teal, lower in orange. There is one matched crossing near 24.324 and multiple independent and opposite crossings between 7 and 25. Two insets enlarge the shortest features.](clip-region.svg)

Every history received its early and late update equally often. The probability q that the histories received different times was 0 for matched, 1/2 for independent and 1 for opposite. At a fixed gain the difference in mean squared contrast error is affine in q. The two extremes therefore determine whether every pairing agrees. This comparison is between the two fitted weights only.

## Where the choice matters

| Exposure gain, rounded boundaries | Lower RMS contrast error |
|---|---|
| 1/16 to 9.373826 | Depends on pairing |
| 9.373826 to 9.386479 | Higher weight for every pairing |
| 9.386479 to 9.612541 | Depends on pairing |
| 9.612541 to 19.052448 | Higher weight for every pairing |
| 19.052448 to 20.583141 | Depends on pairing |
| 20.583141 to 20.940041 | Higher weight for every pairing |
| 20.940041 to 22.194834 | Depends on pairing |
| 22.194834 to 24.134567 | Higher weight for every pairing |
| 24.134567 to 24.323918 | Depends on pairing |
| Above 24.323918 through 64 | Lower weight for every pairing |

Use the open intervals at the exact crossings. In every region where pairing matters, matched timing favors the higher weight and opposite timing favors the lower one. We found no region with the reverse pattern. At each of the first eight boundaries opposite timing ties and all other pairings favor higher weight. At the final boundary matched timing ties and all other pairings favor lower weight.

For independent timing the crossings, rounded to six decimals, were 7.191760, 8.296245, 8.701577, 8.842770, 19.390923, 20.197319, 21.617912, 21.630290, 21.679340, 21.748656 and 24.243067. The higher weight wins at the low end. Each crossing changes the sign. Narrow regions like the one between 21.617912 and 21.630290 can easily fall between sampled gains.

## Checks and limits

The [sweep](clip_region.py) uses the [original exact sign calculation](ClipCrossing.md) on each timing design. It constructs independent timing directly from all four combinations, then verifies the coefficient identity on every interval. All three designs had 12,603 internal clipping thresholds, with no tangencies, breakpoint ties or zero intervals. At the original six gains, applying the 10⁻¹⁰ RMS tie band changed none of the signs. The continuous analysis uses exact zero.

Run `python -B penalties/test_clip_region.py` for outward-rounded gain brackets, panel IDs 0 through 2 in the order matched, independent and opposite, and the six original gain checks. Negative signs favor higher weight. The [independent check](test_clip_region.py) uses a separate material and light calculation two millionths of a gain unit outside each bracket and in each intervening region. The [figure](clip_region_figure.py) uses rounded positions.

[Plan](ClipRegionPlan.md) · [Two readouts with variable pairing](ClipPair.md). These numerical signs concern the original 164 synthetic pairs. They imply neither visible differences nor that a measured camera would preserve the narrow crossings.

[How far apart were the scores?](ClipMargin.md) checks numerical separation between every pair of successive crossings.

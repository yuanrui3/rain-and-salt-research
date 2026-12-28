# A narrower interval from the full slope disk

For the [two synthetic roughness bands](RingBands.md), the smallest independent relative error allowance permitting a collision of all five readings lies between **4.77672% and 4.77778%**. We bound this unknown threshold over every allowed pair of tilt directions and lengths. The upper bound is still the same [diagonal construction](RingTilt.md). We have no proof that it is optimal.

## Why both sites can be sorted

As in the [one-axis argument](RingEnvelope.md), divide each ring reading by its site's vertical reading. Bound the minimum of the four smoother-to-rougher ratios from above. The fifth ratio is one, so a cap c below one gives an error floor (1 − √c)/(1 + √c).

At each site, brightness increases with signed slope at fixed height. If a ≤ b and u ≤ v are positive intensities, the smaller ratio in the crossed pairing is a/v. Both ratios a/u and b/v are at least as large. Removing inversions therefore cannot decrease the minimum. It suffices for this upper bound to pair the sorted intensities. The four signed slopes at each site are two opposite pairs, so sorting them corresponds to reflecting and permuting the axes to put the larger magnitude first and both slopes nonnegative. The sites retain their own tilt lengths. This simplification applies to the bound, without assuming the actual lamps can be reordered separately in an observation.

## Covering the slopes

Each site has two slope coordinates s ≥ t ≥ 0 with s² + t² ≤ 1/99 and z² = 1/(1 + s² + t²). Begin with four intervals [0,0.101] for the two sites together. Bisect all four coordinates of every retained box. Reject boxes whose lower corner violates a disk or for which the first coordinate must be smaller than the second.

On the smoother site use the upper corner's squared radius, capped at 1/99, to bound z from below. On the rougher site use the lower corner for an upper bound. The same z bound applies to all four lamps at that site. Use the [previous monotonicity bounds](RingEnvelope.md) for each signed slope and the separate cap for high exponents. The minimum of the four componentwise upper ratios is an upper bound on that box's minimum ratio.

At the diagonal witness the four normalized ratios coincide below one. Writing e for its collision threshold, their value is ((1 − e)/(1 + e))². Using 0.04777775795 as a lower bound on e gives an upper cutoff on that value. We stop refining boxes with caps at most this cutoff and carry the cutoff forward in the global maximum. Thus even a box slightly better than the witness but within rounding uncertainty remains covered.

## Results

| Depth | Children examined so far | Boxes retained | Error floor, rounded down |
|---:|---:|---:|---:|
| 4 | 1,520 | 207 | 4.51087% |
| 6 | 13,008 | 596 | 4.70883% |
| 8 | 30,112 | 447 | 4.76092% |
| 10 | 44,384 | 433 | 4.77364% |
| 12 | 58,448 | 447 | 4.77672% |

No resource stop was reached. At the last depth 598 children failed a geometric constraint and 6,091 fell below or at the cutoff. The remaining 447 boxes are unresolved regions of a relaxation. Their count is neither a probability nor a count of distinct solutions.

[Plan](RingBoxPlan.md) · [Code](ring_box.py) · [Full traversal counts](ring-box.txt). The check compares enclosures with the original synthetic shader at fixed diagonal and asymmetric tilts. This is a worst-case guarantee for the stated response and error law. It does not estimate noise in a camera or the accuracy of a learned material.

[An independent traversal](RingAudit.md) verifies the counts and checks the sorted pairing.

[Matched neural and reference sites](RingSites.md) test whether the band assumptions apply to the timing study.

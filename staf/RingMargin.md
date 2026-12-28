# Exact gain information did not always identify weather order

The eight-bit [reference experiment](RingReference.md) separated every opposing pair on instance zero when the gain was known exactly. Across all 16 synthetic training instances, **five pairs still admitted a common observation**, one on instance 8 and four on instance 9. Adding the vertical lamp removed none of these matches.

## A quick sufficient check

Let a ≥ b be two candidate brightnesses at the same UV and lamp. Each prediction has an independent relative error allowance of 1%. Each gain lies in [0.95,1.05]. If the same metadata can describe two different gains, suppose that their ratio in either direction cannot exceed R, where 1 ≤ R ≤ 1.05/0.95.

Let g multiply a and h multiply b. The smallest possible signed gap at these gains is 0.99ag − 1.01bh. Since h ≤ Rg, this is at least g(0.99a − 1.01bR). A gap of one whole code step rules out matching codes regardless of position within the rounding cell. Therefore this coordinate suffices if

    R ≤ (0.99a − 1/(255 × 0.95)) / (1.01b).

This is also necessary for that particular full-step guarantee. Choose g = 0.95 and h = 0.95R. A bound below one supplies no certificate. Failure to reach a whole step leaves open the possibility that even a smaller gap straddles a rounding boundary.

## Where the shortcut loses information

For each candidate pair take the largest bound across coordinates. For each instance take the smallest such bound across all 36 pairs. The following results were identical with four and five lamps.

| Maximum gain ratio | Pairs certified out of 576 | Whole instances certified out of 16 |
|---:|---:|---:|
| 1 | 454 | 4 |
| 1.005 | 378 | 0 |
| 1.01 | 256 | 0 |
| 1.02 | 44 | 0 |

At exact gain the shortcut leaves 122 pairs undecided. The full rounding test excludes 117 of those as well, bringing the number of completely separated instances to 14. Different coordinates can rule out matches at different gains.

Making a single retrospective choice of UV and lamp per instance certifies the same four instances at ratio one. No one coordinate certifies all instances. The best global choice changes from UV 12, lamp 3 to UV 5, lamp 4 after adding the vertical light. Both bounds remain below one. Indices start at zero.

The [full table](ring-margin.txt) lists limiting pairs as instance/AB index/BA index, and coordinates as UV.lamp. Candidate indices follow one step, four steps, continuous, with reference before neural for each. The weakest pair-specific result in both designs was instance 8, continuous reference AB versus one-step neural BA. Bounds are rounded for reporting. The [calculation](ring_margin.py) uses rational comparisons and independently checks all four cutoffs at the vertices of the constrained gain polygon. The [plan](RingMarginPlan.md) covers previously inspected training instances only. No metadata precision is claimed for a real sensor.

[Exact ratio decisions](RingRatio.md) resolve every remaining pair at the four gain limits.

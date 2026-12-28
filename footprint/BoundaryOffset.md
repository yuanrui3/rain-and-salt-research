# At five bits, moving thresholds changed the count from 7 to 200

[Plan](BoundaryOffsetPlan.md) · [Extremes and witnesses](foot-boundary-offset.txt) · [Sweep](foot_boundary_offset.py) · [Direct verification](test_foot_boundary_offset.py)

The centered five-bit result preserved the [mean reversal](BoundaryBits.md) in only 26 of 201 phases. Keeping the same bit depth and moving all thresholds together could preserve it in as few as 7 or as many as 200. The average count across offsets rose from four bits to five even though the centered count fell.

| Bits | Center | Minimum | Maximum | Average | Phases reversing at every offset | Best count also preserving whether any site increased |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 182 | 0 | 194 | 88.52 | 0 | 92 |
| 5 | 26 | 7 | 200 | 109.18 | 0 | 98 |
| 6 | 181 | 140 | 199 | 180.74 | 13 | 85 |
| 7 | 201 | 198 | 201 | 200.46 | 182 | 70 |
| 8 | 201 | 201 | 201 | 201.00 | 201 | 102 |
| 10 | 201 | 201 | 201 | 201.00 | 201 | 142 |

At eight bits **every offset preserved both mean directions for every phase**. Even the best common offset preserved those directions and the individual yes/no decision for only 102 phases. These are separate optimizations. The extreme offsets in the archive use units of 2⁻⁶⁰. [Exact input replay](BoundaryFixture.md) separates the precision of those offsets from numerical variation in the model.

For a fixed offset u in [0,1), code x as floor(Lx + u), with L = 2ᵇ − 1. The same u applies to both orders, both times, all sites and all phases. The code changes only at known thresholds. We swept these thresholds together and independently reconstructed constant intervals directly from the endpoints. The witness at each tied optimum is the earliest offset.

For any x, the integral of its code over u equals Lx. At every offset the code is monotone in x, so the integral of an absolute code difference equals L times the original absolute difference. The two signed changes therefore integrate to their unrounded values after scaling. A sign decision need not follow that identity. This is sensitivity to where a fixed grid falls, without any stochastic model for a renderer.

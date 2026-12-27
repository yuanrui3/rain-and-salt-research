# Does the timing result depend on which sites we keep?

**Every fixed selection of sites gave the same direction.** Across the 164 previously studied storm pairs, increasing the interaction weight raised the pooled drift of roughness and shading normals. This held with either eight-bit or continuous frost. It even held when we retained just one site, whichever site we chose. The result applies to these 16 positions and these storms.

The [fixed-site plan](StormSitesPlan.md) selected sites 0, 1, 4, 7, 11 and 13 from a separate [displacement experiment](../contact/Passive.md). We checked the same ordered four-by-four grid and phase 100 in the weather replay. The earlier test rounded roughness at the output. Here the eight-bit option rounds frost at the input. The material outputs remain in floating point. Reference coverage varies with the simulated state.

## What we measured

Each pair reverses wet and dry weather. At each location and update schedule, subtract the dry-first material value from the wet-first value. Subtract the early-schedule contrast from the late one. Square the result, summing the three components for a shading normal. Average over pairs and selected sites before taking the square root. We compare the [published methods](README.md), subtracting the main method’s RMS from the method called both. A positive difference means more drift for both. This is a stability comparison. It cannot tell which output is closer to the physical truth.

The table gives RMS drift and its difference in millionths of the corresponding material units. The last three columns show the smallest and largest differences after dropping one of the six sites and the omitted site giving the smallest difference.

| Frost | Channel | Main, 16 | Both, 16 | Change, 16 | Main, 6 | Both, 6 | Change, 6 | Min, 5 | Max, 5 | Omitted |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| byte | rough | 660.4941 | 769.8042 | 109.3101 | 643.5534 | 751.1790 | 107.6256 | 101.1713 | 113.0584 | 1 |
| byte | normal | 101.9324 | 120.3377 | 18.4053 | 90.5217 | 106.0875 | 15.5658 | 11.7053 | 17.0433 | 11 |
| continuous | rough | 332.4061 | 342.7749 | 10.3688 | 326.8917 | 336.9267 | 10.0350 | 9.4514 | 10.5538 | 4 |
| continuous | normal | 55.2546 | 57.1006 | 1.8459 | 50.5450 | 52.0022 | 1.4572 | 1.1737 | 1.5957 | 11 |

For each row all six possible omissions retained the full-panel direction. Across the entire grid, all 4,368 five-site panels and all 8,008 six-site panels gave higher drift. There were zero lower results and zero ties for each panel size in every row. The tie band was ±10⁻⁹ in the original RMS units.

## Why every fixed weighting agrees

Let x and y be the two vectors of per-site mean squared drift, one entry per site. A fixed weighted average of y − x lies between the smallest and largest entries when the weights are nonnegative and sum to one. The table reports these limits in squared units. Dividing the minimum by the sum of the square roots of the separate maxima of x and y gives a conservative lower bound on the RMS increase in original units. Even the smallest bound exceeds the tie band.

| Frost | Channel | Minimum squared change | Maximum squared change | RMS lower bound |
|---|---|---:|---:|---:|
| byte | rough | 7.636852e-08 | 2.328151e-07 | 4.441186e-05 |
| byte | normal | 1.675254e-11 | 1.396095e-08 | 4.145261e-08 |
| continuous | rough | 3.273106e-09 | 1.010496e-08 | 3.947498e-06 |
| continuous | normal | 6.872239e-13 | 6.940892e-10 | 3.548562e-09 |

Here squared change means a difference of mean squares, never the square of a difference. The proof requires the same site weights for every pair, both methods and both schedules. [Changing the sites between storms](MovingSites.md) can reverse one of the comparisons.

Run `python -B penalties/test_storm_sites.py` from the repository root. The [calculation](storm_sites.py) uses the audited training replay and checks all eight pooled scores against [the original results](packing.txt) before scoring subsets. The [test](test_storm_sites.py) groups the signed changes in a second arithmetic order and checks every subset. None of these subsets supplies new weather or independent validation.

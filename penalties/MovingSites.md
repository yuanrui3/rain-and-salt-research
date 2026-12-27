# Losing one site per storm can reverse the normal comparison

With continuous frost, increasing the interaction weight raised pooled normal drift by **1.4572 millionths** on six fixed sites. Every fixed choice of five of those six retained the increase. When we allowed a different omission in each storm, one assignment instead gave a **decrease of 0.9995 millionths**. The same five locations within a storm were used for both histories, both schedules and both methods.

The [fixed-site result](StormSites.md) therefore does not guarantee the ranking when coverage changes which sites are scored. This [follow-up](MovingPlan.md) constructed adverse selections using the errors of both methods. It tests sensitivity. It does not model what a camera would miss.

## Selecting the sites

Within each storm pair and site, compute the squared drift for both minus the squared drift for main. To minimize the average of these differences, keep the k smallest differences in each storm. To maximize it, keep the k largest. The choices are independent across storms, so selecting separately gives the exact extrema of the mean squared drift difference. Among ties we use increasing site order for the low end and decreasing order for the high end.

In the table, 5/6 uses the six fixed locations from the earlier test. The other rows select from all 16 sites. The 1/16 row also gives the extremes over arbitrary normalized nonnegative site weights per storm because the objective is linear in those weights.

The two mean-square columns are in original squared units. For each selection we also report the change in pooled RMS in millionths. These RMS values witness the signs but need not be the extrema of RMS change. Each channel and precision has its own selection. A single subset sequence need not achieve all of these bounds.

| Frost | Channel | Kept | Min mean-square difference | RMS there | Max mean-square difference | RMS there |
|---|---|---|---:|---:|---:|---:|
| byte | rough | 5/6 | 1.050128e-07 | 74.2401 | 1.939238e-07 | 135.3871 |
| byte | rough | 15/16 | 1.417298e-07 | 99.7784 | 1.720563e-07 | 119.1537 |
| byte | rough | 5/16 | -2.802607e-08 | -19.6278 | 3.281851e-07 | 226.9192 |
| byte | rough | 1/16 | -7.930767e-08 | -66.3328 | 3.755890e-07 | 239.8884 |
| byte | normal | 5/6 | 4.360995e-10 | 2.3041 | 5.142624e-09 | 25.1102 |
| byte | normal | 15/16 | 2.534404e-09 | 11.4392 | 5.174920e-09 | 23.0298 |
| byte | normal | 5/16 | -7.408528e-09 | -38.7830 | 1.725061e-08 | 60.5637 |
| byte | normal | 1/16 | -1.216867e-08 | -77.7542 | 2.743906e-08 | 141.5226 |
| continuous | rough | 5/6 | 3.397912e-09 | 5.1702 | 9.705566e-09 | 14.6059 |
| continuous | rough | 15/16 | 5.917948e-09 | 8.7856 | 8.056806e-09 | 11.9203 |
| continuous | rough | 5/16 | -5.536735e-09 | -8.3452 | 1.945046e-08 | 28.3398 |
| continuous | rough | 1/16 | -8.839448e-09 | -13.3119 | 2.324343e-08 | 33.2938 |
| continuous | normal | 5/6 | -9.947091e-11 | -0.9995 | 3.617856e-10 | 3.9655 |
| continuous | normal | 15/16 | 9.674114e-11 | 0.8822 | 2.999807e-10 | 2.7518 |
| continuous | normal | 5/16 | -7.475016e-10 | -5.8106 | 1.266370e-09 | 10.5196 |
| continuous | normal | 1/16 | -1.181286e-09 | -7.6881 | 1.867307e-09 | 12.7411 |

When only one of the 16 sites was dropped per storm, every mean-square difference stayed positive. When five of 16 could be selected, both signs were attainable in every row. No reported RMS witness fell within the ±10⁻⁹ tie band in original units.

Run `python -B penalties/test_storm_sites.py`. The [selector](moving_sites.py) provides the site indices for both witnesses. The [test](test_storm_sites.py) compares every storm’s extrema to explicit subset enumeration using the independent arithmetic order and recomputes the two RMS scores. All results reuse the 164 training pairs.

A [minimum-change calculation](StormSwitch.md) finds a reversal after changing the default omission on only three storm pairs.

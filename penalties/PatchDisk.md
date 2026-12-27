# What changes under a wider light?

The [packed peak](PatchLight.md) came from phase 251, site 8, directly overhead. Both materials gave identical packed inputs there. The guarded and original approximations also gave identical packed inputs to each other. We kept the same site and view and spread a fixed total directional strength uniformly over a circular cap in solid angle.

| Angular radius | Target | Either approximation | Absolute error after averaging | Mean absolute directional error |
|---:|---:|---:|---:|---:|
| 0° | 8.36495 | 4.36737 | 3.99758 | 3.99758 |
| 0.25° | 8.28129 | 4.36336 | 3.91793 | 3.91793 |
| 1° | 7.16199 | 4.26289 | 2.89910 | 2.89910 |
| 2° | 4.87146 | 3.67753 | 1.19392 | 1.78436 |
| 5° | 1.42932 | 1.37805 | 0.05126 | 0.62449 |
| 10° | 0.40230 | 0.39977 | 0.00253 | 0.17375 |

At 5° some directions overshot while others undershot. Summing the responses before measuring error allowed those differences to cancel. The two error columns answer different questions. The first measures response to one extended source. The second measures the average error over separate directional sources.

The largest change between quadrature resolutions was 0.000047. An independent midpoint calculation differed by at most 0.000171. Both met the [planned check](PatchDiskPlan.md). These discrepancies are numerical diagnostics, not formal error bounds. This is one selected site. The peak over all sites could move under a different light. A [normal storage test](PatchSlope.md) covers all full-coverage codes under the original directional lights.

[Calculation](patch_disk.py) · [Independent check](test_patch_disk.py) · [Results](patch-disk.txt)

# Did the wrong taper ever improve the rendered result?

**No history pair improved** against the original analytic hard-reset target when we replaced the intended taper with either the per-call product or its limiting step. This held separately for roughness and normal components at each width. Some changed frost codes tied on the rendering score. At 0.001 mm the product changed 98 frost inputs, but only 34 pairs had higher normal error. Equal squared error alone does not establish identical output. A [restart check](PatchReplay.md) directly compares registered bytes and physical freeze flags.

| Width (mm) | Roughness RMS, intended / product / limit | Normal component RMS, intended / product / limit |
|---|---|---|
| 0.001 | 2.143 / 2.611 / 3.858 | 0.123 / 0.123 / 0.216 |
| 0.005 | 4.725 / 5.569 / 7.529 | 0.214 / 0.277 / 0.402 |
| 0.020 | 9.021 / 10.503 / 13.516 | 0.411 / 0.488 / 0.712 |

RMS values are in byte levels. At the narrowest width the first two normal values differ before rounding (0.122924 versus 0.123209). Each row uses 4,160 depth and query pairs, four phases and 16 centres. The product uses 60 calls per hour. Its [limiting step](PatchLimit.md) is evaluated analytically.

## Three contributions to the same error

Subtract the analytic hard-reset output from the neural output of a given implementation. The signed difference is the sum of three terms.

* A changes the law from hard reset to intended taper under analytic shading.
* B changes the implementation while retaining analytic shading.
* C changes the shading from analytic to neural on the implementation's input.

We summed squared errors and cross terms as integers before division. At 0.020 mm with the product, mean 2AB was +24.5731 squared roughness levels. Mean 2AC and 2BC were −0.0175 and −0.0186. Some contributions thus cancelled in the aggregate, but the implementation change never reduced the pair score. Against the intended analytic target, we likewise found no instance of a worse result that simultaneously improved on the hard target.

The hard law supplies a comparison point, with no calibration to real ice. These are exploratory results on previously inspected synthetic histories. A history pair gets one comparison after summing over the registered sites, phases and relevant components.

[Plan](PatchBiasPathPlan.md) · [Calculation](patch_biaspath.py) · [Independent grouped sums](test_patch_biaspath.py) · [Results](patch-biaspath.txt)

Rows give width, method, group, RMS of A, B, C and their sum, means of 2AB, 2AC and 2BC, counts better, tied and worse than the intended neural path against the hard target, changed frost pairs, and cases better against the hard target but worse against the intended target.

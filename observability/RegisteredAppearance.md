# What a scanned object can establish about a material

A photograph of a static object under another light can test a renderer even if the correct roughness at every site is unknown. A change in weather poses a second question. Did the prediction preserve how much the surface changed? Those questions need different controls.

## Candidate for a fixed-shape comparison

[Stanford-ORB](https://stanfordorb.github.io/) provides scans and images of 14 objects, each captured in three environments. The [authors’ evaluation instructions](https://github.com/StanfordORB/Stanford-ORB#readme) separate same-capture views from relighting the same object in its other captures. The resulting 42 captures reuse the objects. Keep all three together when measuring transfer to an unseen object.

* **Geometry.** [Kuang et al., capture and processing](https://www.proceedings.com/content/075/075280-2033open.pdf) describe alignment of multiple scans, mesh simplification and smoothing. Their normal references come from the processed shape. Use them to check geometric alignment at that resolution. They do not independently measure subpixel shading normals.
* **Registration.** The authors fit materials to studio observations and use them with the scan and lighting to refine camera poses. Lighting itself is estimated from chrome-ball observations. Treat comparisons using these poses as conditional on the supplied registration. Before claiming independent calibration, establish exactly which images influenced each pose, mask and environment estimate. Keep the studio material fit out of candidate inputs when testing recovery from a single in-the-wild capture.
* **Appearance.** With the mesh fixed for every method, compare registered renderings under the supplied target lighting. Report spatial and angular coverage and failed alignments. A smaller image discrepancy supports this relighting task. It cannot uniquely identify roughness or validate weather-driven changes.

This would be an adaptation of the [published benchmark](https://papers.nips.cc/paper_files/paper/2023/hash/92a821f6c25b29241df6985ceb673a85-Abstract-Datasets_and_Benchmarks.html). Score the same sites under the same visibility rule and use one shared geometry and camera convention. The documentation reviewed here supplies no paired weather intervention on the object.

## How a fitted gain can conceal a missing response

[Kuang et al., §4.2](https://www.proceedings.com/content/075/075280-2033open.pdf) describe fitting RGB scales against relighting targets and evaluating same-scene novel views without that rescaling. A relative comparison can be useful when illumination and material scale are ambiguous. For a weather comparison, record which observations share a gain and whether target values enter its fit.

Consider two visits to two sites. The targets are (1, 2) and (2, 4). A predictor repeats (1, 2) at both visits. In a single linear channel, minimize squared residuals for a gain through the origin. The optimum is the dot product of prediction and target divided by the squared length of the prediction, when the latter is positive.

| Gain rule | Gains | Sum of squared endpoint errors | Sum of squared errors in the signed change |
|---|---|---:|---:|
| Fixed unit scale | 1 and 1 | 5 | 5 |
| Fit jointly | 1.5 and 1.5 | 2.5 | 5 |
| Fit separately | 1 and 2 | 0 | 0 |

Separate fitting supplies the missing change from the answers. Conversely, a predictor that doubles both targets has squared endpoint error 25 at fixed scale and zero with a shared fitted gain of 0.5. The endpoint ranking of those two predictors reverses. A constant additive bias at both visits also cancels from the signed change while leaving endpoint error.

For a test of absolute response, calibrate exposure independently, lock the transform across histories and schedules, and report both errors before any target-based normalization. If that calibration is unavailable, limit the claim to relative appearance and show the sensitivity to scale choice. The [exact example](gains.py) illustrates alternative scoring rules.

## Which observations share a gain?

In the pinned Stanford-ORB implementation, the [evaluation script](https://github.com/StanfordORB/Stanford-ORB/blob/8a3bdaeaaf00b5d4768b11e2950090eba73a3ac7/scripts/test.py#L28-L38) enables scale adjustment for relighting and disables it for novel views. The [evaluation loop](https://github.com/StanfordORB/Stanford-ORB/blob/8a3bdaeaaf00b5d4768b11e2950090eba73a3ac7/orb/utils/test.py#L62-L92) scores each image before averaging. For a channel with sufficient predicted energy, the [metric](https://github.com/StanfordORB/Stanford-ORB/blob/8a3bdaeaaf00b5d4768b11e2950090eba73a3ac7/orb/utils/metrics.py#L34-L81) fits a scalar using masked linear pixels within that image. The implementation also handles mask erosion, low energy, brightness, clipping and optional tone mapping. We inspected the source without running the benchmark. The examples isolate the gain choice and omit those other operations.

## Can fitting a gain create drift as well as hide it?

Take two histories A and B with fixed target vectors (1, 2) and (2, 1) under both update schedules. The predictor gets both right under the first schedule. In the [planned comparison](QuartetPlan.md), only the predictions under the second schedule vary.

Each cell gives three sums of squares in order. The first measures endpoint errors. The second measures errors in A minus B within schedules. The third measures how much that predicted contrast changes between schedules. The true change is zero. All values use the same two sites.

| Second schedule | Unit gain | One gain across four images | One gain per image |
|---|---|---|---|
| Repeat | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 |
| Add (1, 0) to both | 2, 0, 0 | 31/28, 25/196, 0 | 3/5, 1/5, 1/5 |
| Double A and triple B | 25, 9, 9 | 11/3, 361/225, 49/25 | 0, 0, 0 |
| Set both to zero | 10, 2, 2 | 10, 2, 2 | 10, 2, 2 |

The common offset cancels before fitting. Separate gains of 3/4 and 7/10 break that cancellation even as endpoint error falls. With different multiplicative errors the same procedure removes all drift. A joint gain preserves zero drift but can still change the magnitude of nonzero drift. No gain recovers a missing signal in the zero control.

The [calculation](gain_quartet.py) uses exact fractions. A [second calculation](test_gains.py) reconstructs each quadratic objective from three samples and subtracts scaled predictions directly. These examples show what a metric can do. They give no frequency estimate or benchmark ranking.

When the uncertainty belongs to the reference instrument, [compare both methods against one calibration](GainBounds.md).

# A depth lookup can hide a persistent contact

[Design](Plan.md) · [Diagnostic](check_ray.py) · [Counts](results.txt)

A tilted plane has different axial depths at the projected surface point and the nearest pixel centre. In this synthetic example a visibility test evaluated at the wrong position discarded all 48 unobstructed tilted cases. At the same time, four matching pixel IDs could miss a thin foreground strip entirely.

## Why the sampling location matters

The four enclosing pixel centres lie on a regular grid. On one plane the reciprocal of linear axial depth is affine in screen position. We therefore interpolate reciprocal depth at the projected point, then invert. An independent ray–plane intersection checks that result. The [original validator](../observability/README.md) already expects the actual projected position. The nearest-depth substitution is a deliberately faulty input to such a test.

Each scene crosses one flat and three tilted planes with 16 subpixel positions. The following counts describe selected stress cases. They cannot estimate a failure rate in a rendered scene.

| Scene | Ground truth | Nearest depth | Reciprocal depth with matching face IDs | With independent boundary knowledge |
|---|---|---|---|---|
| Clear | 64 visible | 48 false rejections | 64 correct | 64 correct |
| Full occluder | 64 hidden | 64 correct | 64 correct | 64 correct |
| Vertical edge | 32 visible, 32 hidden | 24 false rejections | 64 abstentions | 64 abstentions |
| Narrow strip | 48 visible, 16 hidden | 36 false rejections, 4 false acceptances | 16 false acceptances | 64 abstentions |

The last column uses **known synthetic geometry** to exclude footprints containing any face boundary. It also sacrifices 80 visible cases across the two mixed scenes. Matching IDs alone cannot supply this knowledge. A real evaluation needs an independently verified visibility query at the anchor or an adequately justified exclusion rule. We have no measured tolerances for a renderer. A missing observation supplies no evidence of clearing.

## Why this matters after a time skip

A constructed scrape removes film at eight seconds. An uncontacted control retains it until both branches thaw at twelve seconds. Only at fourteen seconds does the stored contact record expire. Four different partitions of each interval matched the direct time predicates in all 48 branch checks. At nine seconds the two branches had different neural roughness and normal outputs at a fixed surface coordinate. The difference is a coverage transition. Its visibility could be assessed at 16 of 64 unobstructed poses with the nearest sample and all 64 with the correctly sampled depth. This is a geometric eligibility count. No image was rendered and no contrast threshold was measured.

Four injected early evictions restored film incorrectly. Reference masking removed all four errors from the final material channels. Check raw state separately even where the output looks clear. This fixture uses a single binary anchor and a prescribed thaw time. No spatial scraping, measured weather response, learned dynamics, renderer quality or real player input is established.

Run `python -B ray/check_ray.py` from the package root with NumPy and assertions enabled. The final output line counts geometrically observable boundary contrasts. Calibration of actual buffers remains a [separate requirement](../calibration/README.md).

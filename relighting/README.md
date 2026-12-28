# When a new light misses the wrong material

Suppose two weather histories leave different surface details. A predictor exchanges the two responses. **It can still render both images perfectly under a new light.** Whether a test catches the mistake depends on which response changes and where the light is placed.

We constructed two examples at one fixed point. In the first, the shading normal tilts to opposite sides of a plane. Every light in that plane gives identical observations. In the second, two different highlight widths give identical intensities at one elevation. Moving the light around at that elevation leaves the ambiguity intact. The view looks straight down at the site throughout.

The table shows the signed intensity difference between the two assigned histories. A zero means exchanging the histories is invisible to this measurement.

| Direction relative to the first light | Opposite tilts | Different widths | Unchanged site |
|---|---:|---:|---:|
| First light | 0 | 0 | 0 |
| Opposite horizontal direction | 0 | 0 | 0 |
| Change elevation only (E) | 0 | −0.126000 | 0 |
| Turn by 90° only (Y) | +0.250189 | 0 | 0 |
| Change both (EY) | +0.264526 | −0.126000 | 0 |

With EY, exchanging the histories gave absolute contrast errors of 0.529052 for tilt and 0.252000 for width. Giving both branches their mean intensity halved those errors while removing all history differences. The [full table](results.txt) also reports absolute branch errors. Tiny signed zeros reflect rounding. The controls use the assigned responses directly. No predictor was fitted.

## Consequence for the experiment

Before evaluating the renderer, test the lighting arrangement with known normal and roughness changes on independent calibration samples. Verify which differences exceed measurement noise. Evaluate the same sites under every reserved light, first with reference state and then with predicted state. Keep registration, coverage loss and physical order effects as separate outcomes. The [decision rule](Plan.md#decision-rule-for-future-independent-data) describes how to compare the physical, fitted and learned materials.

This constructed example uses a simple highlight function. Its width parameter is a proxy with no measured conversion to roughness. The direction EY distinguishes these two chosen pairs. It offers no guarantee for other orientations, mixed parameter changes or real ice. We used no photographs or held-out weather histories. An intensity match cannot by itself validate the recovered surface or explain why it changed.

## Reproduce

From the repository root run `python -B relighting/study.py` and `python -B relighting/verify.py`. The [vector calculation](study.py) uses the [fixed design](Plan.md). The [scalar check](verify.py) expands the formulas at 55-digit precision and checks all 105 quantities in both the computed and archived rows to absolute tolerance 1e−12.

[Pooling registered sites](LightWeights.md) can reverse both error rankings even with identical predictions.

# Matching the ice plane leaves the foreground uncertain

**Every point on a synthetic ice plane kept its image coordinates and axial depth. Two extra pixel centres became visible behind a moving foreground edge. Those two samples reversed which roughness predictor looked more accurate.** Integrating absolute error over the visible area instead kept the same winner.

![Two views of a fixed two-row ice patch. The foreground edge crosses two sampling points.](parallax.svg)

## What can move without disturbing the reference?

The focal length is 1,000 pixels. Move the camera right by *d* metres and add 500*d* pixels to the horizontal principal point. A stationary point at axial depth *Z* moves horizontally by

    shift = 500d − 1000d / Z   pixels.

At 2 m, every target point stays put. At 1 m, the shift is −500*d*. Over the allowed 0 to 0.5 mm translation this foreground edge moves left by up to 0.25 pixel. A second reference at 1 m can distinguish the two endpoint settings. If it agrees with the unshifted projection to within 1/16 pixel, this particular family permits at most 0.125 mm of translation.

## Where the ranking flips

The reference roughness is 1/2. Predictor A errs by 3/8 only between image columns 11 and 12. B errs by 1/8 from 12 to 14. The target covers two full rows. The foreground blocks everything on the target to the left of 11.625 − 500*d*. Both predictors use the same visible support within each view.

| Camera translation | Visible centres | A centre MAE | B centre MAE | A area MAE | B area MAE |
|---|---:|---:|---:|---:|---:|
| 0 mm | 4 | 0 | 1/8 | 9/152 | 2/19 |
| 0.25 mm | 6 | 1/8 | 1/12 | 3/40 | 1/10 |
| 0.5 mm | 6 | 1/8 | 1/12 | 5/56 | 2/21 |

At 0.25 mm the edge reaches the centres at 11.5. The foreground excludes its right endpoint, so both samples enter there. Below that translation A wins. At and above it B wins. On the four centres visible throughout, A always wins, but that comparison omits the entire strip where A errs.

For area integration, let *s* be the exposed width in A's strip. It ranges from 3/8 to 5/8 pixel. A and B have the same denominator of 2 + *s* per row. A's error integral is 3*s*/8, at most 15/64. B's is 1/4. Thus A wins throughout. This integrates the absolute error field directly. Filtering predictions before scoring would define another measurement.

## Limits and checks

The camera and errors are constructed to expose sensitivity. Matching metadata across captures can preserve a shared calibration mistake. The example does not estimate its frequency or test a fitted model, antialiasing pipeline or human preference. The second depth restricts only this one-parameter family.

[Design](ParallaxPlan.md) · [Exact results](parallax.txt) · [Ray and cell checks](test_parallax.py)

Run from the repository root with assertions enabled.

    python3 -B observability/parallax.py
    python3 -B observability/test_parallax.py
    python3 -B observability/parallax_figure.py

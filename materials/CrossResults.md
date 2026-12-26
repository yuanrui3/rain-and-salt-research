# Does the exception follow the phase or the sampled locations?

**Decision under the [published rule](CrossPlan.md) — mixed.**

Each entry is the quadratic error minus the linear error in roughness change. Positive values favor the linear fit. Rows give material phases and columns give the original UV draws. The diagonal was known before crossing.

| Phase / draw | 100 | 101 | 102 | 103 | Mean |
|---|---:|---:|---:|---:|---:|
| 100 | -0.000076996025 | +0.000145262295 | +0.000085755471 | -0.000248781449 | -0.000023689927 |
| 101 | +0.000458371954 | +0.000379127330 | +0.000421404024 | +0.000538818592 | +0.000449430475 |
| 102 | -0.002525378916 | -0.002095813090 | -0.002292481787 | -0.001947256293 | -0.002215232522 |
| 103 | -0.004917024015 | -0.005173515993 | -0.005185288954 | -0.005371717409 | -0.005161886593 |
| Mean | -0.001765256751 | -0.001686234865 | -0.001742652812 | -0.001757234140 | -0.001737844642 |

All eight diagonal method errors matched the rounded archive. Both orders of subtraction agreed within the planned tolerance. The cells reuse the same points and material phases. These comparisons describe one synthetic calibration.

Run `python materials/cross_score.py` to regenerate this table.

# Whose memory survives the skip?

The same exact signal at every visit was compatible with loss between seconds 3 and 4 or between 7 and 8. At second 6 the first surface had returned to zero. The second still had 945/64 micrometres of displacement, about 14.77. The instrument reported 945/64 in both cases.

| Physical rate a | Readout rate b | What carries the response after release? |
|---:|---:|---|
| 0 | 3/4 | Only the instrument |
| 3/4 | 0 | Only the surface |

These are the first conflicting cases under the [fixed ordering](Memory.md). Both share the same two pulses. Without a calibration that bypasses the physical stage, even perfect sampling cannot distinguish these two explanations.

## The full grid

| Observation | Distinct records | Cases with ambiguous a | Ambiguous status at 6 | Ambiguous loss |
|---|---:|---:|---:|---:|
| Exact | 10 | 12 | 6 | 12 |
| Rounded | 10 | 12 | 6 | 12 |
| Rounded with skipped visits | 10 | 12 | 6 | 12 |
| Each of the three with calibration | 16 | 0 | 0 | 0 |

Each row counts 16 ordered cases. Symmetry gives four singleton classes and six pairs. The four physical rates in ascending order have last resolved seconds 3, 4, 5 and 7, each with enough follow-up to bracket loss. Every pair therefore disagrees on loss. Only the three pairs containing 3/4 disagree on status at 6. The sparse visits preserved this partition on the selected grid. They did not directly observe all four loss intervals.

Reading the instrument literally gave the wrong physical status in 6 cases and wrong loss outcome in 11, for either dense policy. Erasing only the instrument history changed its reading at second 6 in 12 cases and flipped its status in 8. All 16 physical histories remained intact. A replay can therefore show a sudden visual change even when the simulated surface has been preserved.

## What makes the calibration informative?

Write c for the independent immediate calibration reading. With exact samples and 0 ≤ b < 1, c = 80(1−b) is positive. At the first driven visit, y₂ = c(1−a), so a = 1−y₂/c. This identifies the physical rate without observing the long tail. The argument fails for a calibration pulse delivered through the material itself. Such a pulse measures the same symmetric product. It also fails at b = 1, when the instrument ignores its input.

A known b gives xₜ = (yₜ−b yₜ₋₁)/(1−b) for consecutive readings. If each reading is rounded with absolute error at most 0.5, the error in this direct inversion is at most 0.5(1+b)/(1−b). At b = 3/4 this is 3.5 micrometres. A reconstructed displacement close to the threshold can therefore need an uncertainty interval even after calibration. This worst-case bound allows independent rounding errors. Matching a full record to a small set of possible trajectories imposes stronger restrictions. Neither formula justifies differencing across a gap as if it were one second.

## Control for a fixed-view material comparison

Even a stationary target can have two other sources of memory. In a [high-speed CMOS sensor study](https://doi.org/10.3390/s23146356), a lag test at 142 thousand frames per second produced different residuals for two pixel designs. The separate LED sequence in Figure 15 ran at 400 thousand frames per second. Neither test sets a lag value for an ordinary camera. In rendering, [temporal antialiasing](https://doi.org/10.1111/cgf.14018) can combine new samples with validated history.

For a future comparison, hold the surface, pose, light and exposure fixed at the scoring frame. Vary only the preceding light. Compare the linear current frame before temporal processing with its displayed counterpart. A difference confined to the display implicates that processing path. If the current frame already differs, the display comparison alone cannot locate the cause. Do not change a frozen evaluation sequence to run this control.

## Reproduction and limits

Run `python -B contact/lag.py` from the repository root and compare with [the exact report](lag.txt). Run `python -B contact/test_lag.py` for a second calculation using a geometric series including equal rates. It checks all 208 visits, the erased history contribution, physical endpoints and record counts. The primary calculation also checks convolution, order exchange, skipped visits and the contact fixture's loss rule.

The cascade is an invented diagnostic. A real calibration may drift, and a nonlinear contact interface need not obey this symmetry. Before interpreting a disappearing track as physical recovery, record an independent release witness and check the instrument against a known reference during unloading. The 10 micrometre threshold has no standing as a field specification.

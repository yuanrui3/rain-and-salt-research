# The pond can preserve the state contrast and change the frost contrast

**Changing the time of one intermediate update left the difference in ice thickness and rime exactly intact. The difference in continuous frost changed by −0.000005987.** Both material models picked up that small change. Eight-bit storage erased it. All six coarse readings rounded to code 9.

[Design published before replay](https://github.com/yuanrui3/rain-and-salt-research/blob/151ce87b87c87ed60adf00bb79b0b893420c0f54/reachable/Plan.md) · [Every state and material score](results.txt) · [Exact identities](test_identity.py) · [Reproduction](#verification)

## How did the two histories arise?

We started from the same liquid state. One pond received 96 minutes of rain at 1 °C followed by 96 dry minutes at 0 °C. The second received the same events in reverse. Both then experienced the same 32 cold minutes at −3 °C. Only the timing of a single intermediate update in those last 32 minutes changed.

In the [synthetic heat equation](../transition/cell.py), positive heat dissipates while the surface is liquid. The duration and rate of that loss depend on the first event. Both histories enter the last block frozen, with different thicknesses and zero rime. While frozen, both add the same thickness. The two-step update deposits exactly the same amount of rime on each branch for any given split.

| Split in minutes | Thickness WD / DW (mm) | Rime on both | Continuous frost WD | Continuous frost DW | WD − DW |
|---|---:|---:|---:|---:|---:|
| 8 + 24 | 0.749715 / 0.739681 | 0.09587627 | 0.03691064 | 0.03614771 | 0.00076293 |
| 16 + 16 | 0.749715 / 0.739681 | 0.09512391 | 0.03662100 | 0.03586405 | 0.00075695 |
| 24 + 8 | 0.749715 / 0.739681 | 0.09587627 | 0.03691064 | 0.03614771 | 0.00076293 |

WD means wet first and DW dry first. The table uses ten-second updates before the common block. A stable contrast permits both states to change equally. Here that change is confined to rime. The frost calculation multiplies it by a different thickness factor in each pond.

## Exact sign

Let r be rime, d = 4/5 its target and k = 23/100 the relaxation rate per hour. An update of t hours multiplies r − d by 1 − kt. For fixed total time T = 32/60, splitting after t makes the product of the two factors equal to 1 − kT + k²t(T − t). Both factors stay positive.

Moving the split from 8 to 16 minutes changes rime by exactly

    Δr = (0 − 4/5) (23/100)² (16 × 16 − 8 × 24) / 60²
       = −529/703125.

Write s(x) = 3x² − 2x³ for x between zero and one. After dividing each thickness by 1.6 mm, the two values of s are 0.45292006 and 0.44355831. They lie in the increasing part of the curve. The frost contrast therefore changes by

    0.85 × Δr × (s_WD − s_DW) ≈ −5.986858528 × 10⁻⁶.

The [replay](experiment.py) checks this identity before rounding using exact fractions. With two-second updates before the common block the sign persisted, giving −5.987281354 × 10⁻⁶. Reflecting the split from 8 to 24 minutes changed nothing, because the two factors just exchange positions. The continuous solution over the common block had zero drift to 10⁻¹² on both comparisons.

## What reaches the shader?

For each site we took the wet-first minus dry-first change at each split, then subtracted the 8-minute result from the 16-minute result. The table gives the root mean square across the same 16 sites, using vector lengths for the change in normal. All numbers in this table are **multiplied by one million**.

| Continuous input | Coverage | Roughness | Normal |
|---|---|---:|---:|
| Analytic material | Reference | 3.911 | 0.706 |
| Neural material | Reference | 3.912 | 0.696 |
| Analytic material | Fully open | 2.507 | 0.450 |
| Neural material | Fully open | 2.508 | 0.443 |

The reference coverage weights were 0.75114 and 0.73374, held fixed across splits. With both weights set to one the drift persisted. With byte input **all eight material comparisons** across the two splits, both coverage settings and both models gave zero drift in both channels. Different coverage can still produce a difference between histories even when their frost codes match.

This establishes a possibility in the released solver that the [finite grid](../penalties/Equal.md) alone could not establish. It does not explain the earlier [penalty comparison](../penalties/README.md). That experiment reflected the split, precisely the control giving zero here. This constructed example estimates neither frequency nor perceptual significance. It compares two deterministic materials without testing relative realism.

The [reflected-step analysis](Reflection.md) explains why the uncorrected cell cannot exhibit this particular failure when the two steps are exchanged under the rate condition of the penalty experiment.

## Verification

From the repository root run the following commands with Python and NumPy.

```sh
python -B reachable/test_identity.py
python -B reachable/surface.py
python -B reachable/experiment.py
python -B reachable/audit.py
```

Direct rational stepping and a geometric progression agreed up to freezing, with a separate linear update at the crossing. The vector solver agreed within 10⁻¹² and reproduced all codes. A [separate calculation](surface.py) evaluated the analytic waves and frozen network site by site and checked the order of subtraction before measuring lengths. The [audit](audit.py) reconstructs signed differences from the printed rows, verifies coverage, rounding and zero controls, and rejects five altered reports. The [complete reproduction](../README.md) compares the regenerated report with the published one.

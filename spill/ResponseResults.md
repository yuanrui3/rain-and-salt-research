# How far can a drying error move a material?

**In the largest test, the usual sum of absolute network paths gave no extra information about either channel.** Keeping some cancellation between paths gave smaller bounds than the full output range in both cases. A further check after scoring shows why the choice of benchmark matters. For roughness alone, a simple bound from the material formula was tighter still.

[Design published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/d338ad8fca1e53031a03e97221d6c97c2fdc1290/spill/ResponsePlan.md) · [Full precision output and first maximizing probes](response.txt) · [Independent checks](audit_response.py)

## What changed?

We evaluated one analytic function and one frozen neural function. For each, only the scalar input changes between evaluations. The coordinates, phase and support mask stay fixed. Suppose the larger input is h and the smaller is at least (1−d)h. For example, d = 1/2 permits one value to be twice the other. A [drying clock](ClockBound.md) with absolute log error at most log 2 would guarantee this condition.

The neural function has two hidden layers. The absolute estimate adds up the magnitudes of all weighted paths from the varying input to an output. The centered estimate groups paths before taking some of those magnitudes. Opposite signs can then cancel. Both estimates bound the same function, with the same weights and outputs.

We called an estimate informative when it was strictly smaller than the full range allowed by the output formula. The analytic bound passed in 8 of 8 cases, the absolute neural bound in 6 of 8, and the centered neural bound in 8 of 8. The only changes in that decision were at d = 1/2, for both roughness and normal direction.

## Bounds and sampled differences

The range limits are 0.66 for roughness and about 0.569390 for the chord between unit tangent normals. The capped bound is the smaller of the raw estimate and that limit. Only the absolute estimate needed capping. The probe columns give the largest differences measured on a finite grid. Each probe value is a lower check on the continuous maximum. Values below are rounded for display. All comparisons with the range used exact squares.

| d | Channel | Analytic bound | Analytic probe | Absolute raw | Absolute capped | Centered bound | Neural probe |
|---|---|---:|---:|---:|---:|---:|---:|
| 1/1024 | roughness | 0.000742 | 0.000630 | 0.002069 | 0.002069 | 0.001267 | 0.000609 |
| 1/1024 | normal | 0.000399 | 0.000160 | 0.001798 | 0.001798 | 0.000944 | 0.000160 |
| 1/64 | roughness | 0.011872 | 0.010078 | 0.033110 | 0.033110 | 0.020269 | 0.009747 |
| 1/64 | normal | 0.006382 | 0.002531 | 0.028771 | 0.028771 | 0.015109 | 0.002535 |
| 1/8 | roughness | 0.094980 | 0.080159 | 0.264878 | 0.264878 | 0.162153 | 0.077712 |
| 1/8 | normal | 0.051055 | 0.018673 | 0.230166 | 0.230166 | 0.120870 | 0.018682 |
| 1/2 | roughness | 0.379920 | 0.297582 | 1.059512 | 0.660000 | 0.648610 | 0.295436 |
| 1/2 | normal | 0.204221 | 0.064743 | 0.920665 | 0.569390 | 0.483478 | 0.063144 |

At d = 1/2 the centered normal bound was about 0.4835 while the largest measured chord was about 0.0631. The bound leaves substantial uncertainty. Both functions had their largest sampled contrasts at h = 1 in every row. We sampled 16 coordinates at one training phase, with 65 choices of h per coordinate and the smaller input set to (1−d)h. Other phases and interior input pairs could differ.

## A stronger roughness benchmark found after scoring

The original range ignores how close the two inputs must be. We subsequently noticed that for any input f the formula places roughness between 0.09 + 0.18 f and 0.09 + 0.66 f, since the correction lies between −1.5 and 1.5. For h ≥ l ≥ (1−d)h the separation in either direction is therefore at most

    0.66 h − 0.18 l ≤ (0.48 + 0.18 d) h ≤ 0.48 + 0.18 d.

At d = 1/2 this gives **0.57 without consulting any weights**, below the centered 0.648610. The original decision against 0.66 stands. It does not establish an advantage over this stronger benchmark. The new argument applies only to roughness and makes no claim about the normals.

## Reproduce

Run `python spill/test_paths.py`, `python spill/test_response_audit.py`, `python spill/report_response.py`, and `python spill/audit_response.py` from the repository root. The two path computations agreed exactly. Scalar and vector evaluations and distances agreed within 10⁻¹². Equal inputs and zero masks gave zero contrasts. No sampled distance exceeded its bound. Two invented responses tested the report checker, which rejected twelve altered records. Run `python spill/test_response_text.py` to verify the displayed numbers and the separate roughness argument.

These calculations describe continuous functions in real arithmetic. The probes use an artificial frost input to represent drying. We measured no image differences, player visibility, hardware precision or physical wetness. A smaller bound does not improve the shader itself.

# Does the pond stay inside the fitted frost range?

**The increase in both shading drifts also occurs among pairs that stay within the fitted range.** Low frost inputs appear in the benchmark and contribute to the increase, but the direction does not depend entirely on them.

The [calibration](../materials/CalibrationAudit.md) fitted the material at six frost levels between 0.10 and 1. Its four evaluation levels were intermediate. The [pond experiment](ShortPaper.md) uses phase 100, already seen in calibration evaluation, and supplies frost in steps of 1/255. Codes 0–25 lie below the fitted minimum. Each history supplies a single code shared by its 16 sites.

Of 328 histories, 143 had zero reference coverage. Among the other 185, the reference fell below the fitted minimum in 59 histories. We found 60 such histories with the lower penalty and early update, and 59 in each other prediction and timing combination. Only one to three active histories per combination matched a fitted level exactly. See [all counts](reader-frost-support.txt).

## Where does the drift come from?

A pair is outside the range if **any** active branch has low frost in the reference or in either schedule for the lower penalty, higher penalty or uncorrected solver. Both penalties are scored on the same groups. A history with zero coverage cannot move a pair outside the range.

| Group | Pairs | Roughness, lower | Roughness, higher | Normal, lower | Normal, higher |
|---|---:|---:|---:|---:|---:|
| Both uncovered | 63 | 0.000 | 0.000 | 0.000 | 0.000 |
| All active inputs in range | 58 | 326.509 | 462.703 | 7.148 | 10.579 |
| At least one below range | 43 | 109.744 | 129.896 | 3.242 | 3.902 |

The entries are contributions to **mean squared** contrast drift multiplied by 10⁹. At each site we compute wet-first minus dry-first roughness or normal, subtract the early contrast from the late contrast and square the scalar or vector length. We average the 16 sites, sum over the group and divide by all 164 pairs. To recover the published RMS drift, sum a column before rounding, divide by 10⁹ and take the square root.

This retrospective decomposition uses predictions to define group membership. It cannot isolate the effect of extrapolation. A frost input within range also gives no assurance of accuracy for a different material, spatial pattern or physical surface.

[Plan](ReaderFrostSupportPlan.md) · [Calculation](reader_frost_support.py) · [Replay and denominator checks](test_reader_frost_support.py)

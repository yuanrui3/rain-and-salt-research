# Why the shading drift ranking reversed on one storm

With continuous frost the higher training weight produced less roughness and normal drift on the [fixed example](TimingPrecision.md). With byte frost it produced more. **The difference in residual size alone was enough to reverse both rankings.** Alignment between the residual and the continuous change widened both gaps. Elsewhere in the same sample, dropping the alignment term lost one of ten normal reversals. A [precision sweep](FrostDepth.md) found nine pairs still disagreeing with at least one continuous ranking at sixteen bits.

## How large was the shift?

For each weather history compare wet-first with dry-first at the same site, then take the late contrast minus the early contrast. Drift is the root mean square of these changes across 16 sites. For normals we sum the squares of the three vector components before averaging sites. The table shows drift multiplied by one million for the neural material with reference coverage. Values are rounded.

| Channel | Lower continuous | Lower byte | Higher continuous | Higher byte |
|---|---:|---:|---:|---:|
| Roughness | 392.354374 | 0.000000 | 366.912673 | 1823.401001 |
| Normal | 58.418301 | 0.000000 | 53.386824 | 273.839303 |

Let C be the continuous signed change and R the signed byte change minus C. At each site the squared byte change is

    ‖C + R‖² = ‖C‖² + ‖R‖² + 2 C·R.

Average over sites and subtract the lower weight’s result from the higher weight’s. The first three numeric columns sum to the fourth up to rounding. These are changes in **squared** drift multiplied by 10¹². Each row holds to the printed precision with both reference and predicted coverage. The last column gives the direction of the RMS comparison when we omit the alignment term from each arm.

| Material | Channel | Continuous | Residual | Alignment | Byte | Without alignment |
|---|---|---:|---:|---:|---:|---|
| Neural | Roughness | -19317.044673 | 1967562.172633 | 1376546.083635 | 3324791.211595 | Higher |
| Neural | Normal | -562.544891 | 45262.019585 | 30288.489372 | 74987.964067 | Higher |
| Analytic | Roughness | -19301.782868 | 1967683.977016 | 1376807.644179 | 3325189.838327 | Higher |
| Analytic | Normal | -574.255984 | 44834.004415 | 29800.001466 | 74059.749897 | Higher |

The residual here is the change in the material response caused by rounding the frost input. It includes the material’s nonlinear response. Removing the inner product is a way to interpret the sum. It does not simulate a realizable shading pipeline.

## What happened across the 164 pairs?

Count strictly lower continuous drift and strictly higher byte drift with the higher weight. Use the same absolute tie band of 10⁻⁹ on RMS differences throughout. The last column counts how many of these reversals still occur when we omit alignment. For both channels we require the two reversals on the same pair.

| Channel | Reversals | Retained without alignment |
|---|---:|---:|
| Roughness | 10 | 10 |
| Normal | 10 | 9 |
| Both | 9 | 9 |

Each of the four material and coverage configurations gave these totals. The missed normal reversal therefore lay outside the nine joint cases in each configuration. Equal counts alone cannot identify the same storm across configurations. These are drift comparisons on previously inspected synthetic training data. The counts do not require a change in accuracy and cannot establish visible flicker.

The [design](RoundingTermsPlan.md) followed the earlier [pooled check](Precision.md). Run `python -B penalties/test_rounding_terms.py` for the [calculation](rounding_terms.py) and [controls](test_rounding_terms.py). A separate calculation groups by weather history before subtracting and checks terms and RMS directions at 60-digit precision using the same floating-point material fields.

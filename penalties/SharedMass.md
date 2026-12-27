# One transfer reverses both continuous shading rankings

[Separate minimum distances](PairMass.md) allowed the scoring weights to change differently for each channel. A single redistribution also works. Moving about **0.483% of total weight** from one synthetic storm pair to another in the same fold reversed both continuous shading comparisons. The thickness and both eight-bit directions stayed unchanged. Every weight remained positive and below twice its original value.

## What is the smallest change?

The minimum for removing both continuous increases is about **0.356%**. At that point roughness drift is already lower under the higher interaction weight and normal drift ties. Every solution must move at least the amount needed for the normal channel alone. One transfer achieved that lower bound exactly. This proves minimality even if several transfers are allowed within folds under the same caps. Strictly reversing both requires moving more. The displayed interior example is one choice above the boundary.

We considered every ordered pair of distinct storms within each of four folds, with sizes 45, 42, 39 and 38. Of 6,590 possible transfers, 36 permitted a strict reversal of both continuous rankings while retaining the other three directions. This count describes a finite search on previously inspected synthetic examples. It gives no probability of a reversal in use.

## Verification

Each signed difference in mean squared drift changes linearly with transferred weight. For the two continuous channels take the later of the two zero crossings. Require both increases to vanish by the one-pair capacity of 1/164 and strictly before any preserved channel loses its direction. The [check](shared_mass.py) also evaluated every boundary and one interior point between consecutive boundaries. It recomputed each arm's weighted score for the two witnesses with exact rational arithmetic on the original binary64 energies.

Columns after the transferred mass are thickness, byte roughness, byte normal, continuous roughness and continuous normal. L means lower drift under the higher interaction weight, H higher and T tied. Displayed masses are rounded. Replaying a rounded value need not reproduce an exact tie. The [rounded interior example](MassTolerance.md) retained both strict reversals at the original reporting tolerance.

```
total weak strict 6590 36 36
minimum 0.0035581019 attains bound True
0.0035581019 L H H L T
0.0048278314 L H H L L
```

Run `python -B penalties/test_shared_mass.py` for the [planned comparison](SharedMassPlan.md) and [boundary cases](test_shared_mass.py). The example changes scoring only. It does not address refitting, new weather or perceptual quality.

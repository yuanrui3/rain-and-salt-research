# Identical marginal weather probabilities, different mean material contrasts

All three synthetic weather laws give a high goal half the time in expectation at every step. What changes is how often a goal repeats. With exact states, increasing the repeat probability from 1/8 to 7/8 reduced the RMS roughness contrast of an 18-reading average from 0.000797 to 0.000442. This is one controlled example. [Matching all transition counts](QuietOrder.md) still leaves uncertainty in individual histories.

## Counting pairs of readings

Use the same [two full-coverage material inputs](QuietSpacing.md). Each split contributes the same signed material difference. If C readings split, the average contrast is C/18 times the permanent split contrast. Taking RMS over histories and sites therefore multiplies the permanent split RMS by √E[C²]/18. Write pᵢ for the probability of a split at stamp i. Assuming independent indicators would replace E[C²] with (Σ pᵢ)² + Σ pᵢ(1 − pᵢ).

That shortcut can err in either direction. For exact states it overestimates the RMS factor at repeat probability 1/8 and underestimates it at 1/2 and 7/8. At three fractional bits all three directions reverse. Even independent goal choices can yield dependent split readings because both states carry history forward.

## Complete results

Each row gives fractional bits (0 denotes exact states), numerator of the repeat probability over 8, expected count, true and independence-based second moments, and corresponding RMS factors. Exact and 12-bit rows end with true RMS contrasts for roughness and raw normal vectors. The initial stamp counts. We average parameters before taking distances.

```
0 1 7.4786259 56.503704 57.235701 0.41760525 0.42030155 0.00079721237 0.00010453676
0 4 6.2214508 40.662277 40.471409 0.354261 0.35342857 0.00067628759 8.8680154e-05
0 7 4.0233974 17.362574 17.059528 0.23149124 0.22946212 0.00044191895 5.7947893e-05
2 1 3.5714286 13.44898 13.185045 0.20373806 0.20172899
2 4 3.9998474 19.994019 17.035664 0.24841484 0.22930157
2 7 6.2747308 69.066732 42.180762 0.4617022 0.3608151
3 1 6.4588592 47.840547 44.190695 0.38426034 0.36931157
3 4 3.9998474 16.997711 17.035664 0.229046 0.22930157
3 7 3.4435226 12.417682 12.909051 0.19577073 0.19960649
4 1 9.8559197 101.984 99.695068 0.5610396 0.55470787
4 4 6.4376526 44.630356 43.32703 0.37114419 0.36568484
4 7 4.1118142 18.012147 17.857775 0.23578177 0.23476923
6 1 7.9157711 63.63928 64.270117 0.44319017 0.44538136
6 4 5.9658508 37.457642 37.278048 0.34001471 0.33919862
6 7 3.9301358 16.478168 16.235824 0.22551839 0.2238539
8 1 7.5503066 57.668062 58.361061 0.42188606 0.4244134
8 4 6.2347946 40.857307 40.648835 0.35510956 0.35420244
8 7 4.0234046 17.364754 17.059582 0.23150577 0.22946248
10 1 7.4759 56.476729 57.194676 0.41750556 0.4201509
10 4 6.2107162 40.527061 40.330058 0.35367149 0.35281084
10 7 4.0236957 17.363827 17.062225 0.23149959 0.22948026
12 1 7.4763073 56.480378 57.20106 0.41751905 0.42017435 0.0007970478 0.00010451518
12 4 6.2125397 40.548004 40.354366 0.35376286 0.35291715 0.00067533664 8.8555458e-05
12 7 4.0233716 17.362193 17.059298 0.2314887 0.22946057 0.00044191411 5.7947257e-05
```

Run `python -B inheritance/test_quiet_moment.py`. The [planned control](QuietMomentPlan.md) weights all 131,072 goal sequences. A sequence with j changes has weight r^(16−j)(8−r)ʲ divided by 2·8¹⁶. An independent tree expansion groups histories by j and sums all ordered pairs of split indicators. Mean counts under fair weather reproduce the [earlier control](QuietChance.md). A network batch checks each attained count for exact and 12-bit states at 16 sites. These laws are synthetic and the reported parameter differences do not establish visibility.

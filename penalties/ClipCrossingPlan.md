# Where does the contrast error ranking change?

The [grid comparison](ClipTransfer.md) showed a strict reversal of contrast error at 15° and gain 64. This is a retrospective continuation on that ring only. Before searching intermediate exposures, keep the 164 storm pairs, both schedules, 16 sites, eight lamps, higher and lower predictors and analytic target frozen. Let b = 1/g be the ceiling in original signal units, 1/64 ≤ b ≤ 16. No normalization by the number of unsaturated readings. Study only contrast error.

For each of the 41,984 cells, form

    e(b) = min(p₁,b) − min(p₂,b) − min(t₁,b) + min(t₂,b),

where p and t are predicted and reference values and subscripts identify histories. Let D(b) be the sum of higher e² minus lower e². Its sign ranks pooled RMS errors. Use exact dyadic values of the frozen computed binary64 endpoint signals. This is conditional on these values, without a model of earlier rounding. The continuous sign analysis uses mathematical zero. Keep the published 1e-10 band for the original six gain decisions as a separate check.

Sweep sorted distinct ceilings between the two limits. Maintain exact integer quadratic coefficients on each open interval by updating only affected cells. Check continuity at every breakpoint, including simultaneous changes of equal readings. Identify all sign-changing roots, tangencies, exact breakpoint zeros and identically zero intervals. For interior roots give rational brackets of width at most 1e-9 in gain units or an exact rational root. Check root counts using an independent vertex or discriminant argument. Report the number of distinct internal breakpoints, signs in increasing gain order and whether the reversal at 64 persists throughout [60,64]. Include every outcome even if the comparison has several reversals.

Validate exact coefficients against direct rational sums at both limits and at least three evenly spaced internal ceilings, as well as against independent recomputation at one point on either side of every isolated crossing. Exercise invented endpoint ties, a double root, a zero interval and a breakpoint crossing. Retain all synthetic limitations. Do not infer robustness to sensor changes or new storms.

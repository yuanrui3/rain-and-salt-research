# How evenly must two light orders be weighted?

With the neural material, a 45/55 mix of the two crossed acquisition orders leaves **about 41 times the error** of their equal average. Yet that mix still beats either single sweep with the same light order for both schedules. Which standard we use matters.

This is a retrospective calculation from [one synthetic history pair](README.md). Each error is a signed vector over 16 sites and four lights relative to simultaneous observation. Weight the one-forward, four-reverse estimate by w and the one-reverse, four-forward estimate by 1−w. The same weight applies to every entry. A [lamp-specific comparison](SweepLamp.md) relaxes that restriction. At w = 0.5 this is also the mean of the two matched sweeps.

For the neural material, staying within twice the equal-weight RMS requires a symmetric tolerance of about **0.208 percentage points** around 50%. Merely staying at least as accurate as both matched sweeps allows **5.938 percentage points**. The analytic material gives similar limits. These are sensitivity calculations, not recommended capture settings.

## Recovering the curve

Let x and y be the two crossed RMS errors in that order, m their signed average's RMS error and d = w − 0.5. Expanding the squared error gives

    m² − L d + Q d²,     L = y² − x²,     Q = 2x² + 2y² − 4m².

The minimum occurs at d = L/(2Q) here. At radius r the larger endpoint has squared error m² + |L|r + Qr². For threshold T solve Qr² + |L|r = T² − m², capped at r = 0.5. For twice the error use 3m² on the right. We varied each reported RMS by half its last decimal unit and propagated the coefficient ranges separately, allowing a conservative envelope. This addresses rounding only.

The [archive](results.txt) illustrates why the norm of a difference matters. For the first neural crossed estimate, the change in drift magnitude was 0.000043891012, whereas the RMS error of the signed entries was 0.000430527492. No sign reversal occurred in that comparison. A constructed test reverses all 64 signs while preserving the magnitude exactly.

## Numerical checks

Columns give the central estimate and the lower and upper sensitivity limits, rounded to 14 decimal places. Rows give optimal weight, minimum RMS error, symmetric radii against the better matched sweep and twice the equal-weight error, then RMS errors at weights 0.45 and 0.55.

```
reference
optimum 0.50006530525265 0.50006530467360 0.50006530583170
minimum 0.00000105853729 0.00000105853676 0.00000105853782
same 0.05925974204531 0.05925974080735 0.05925974328328
double 0.00206146396889 0.00206146240323 0.00206146553454
w45 0.00004325475917 0.00004325475861 0.00004325475974
w55 0.00004314198371 0.00004314198315 0.00004314198427
neural
optimum 0.50006255592071 0.50006255533995 0.50006255650147
minimum 0.00000106107237 0.00000106107185 0.00000106107290
same 0.05938173531244 0.05938173407060 0.05938173655428
double 0.00207524244263 0.00207524087144 0.00207524401382
w45 0.00004312493179 0.00004312493123 0.00004312493235
w55 0.00004301722316 0.00004301722260 0.00004301722372
```

Run `python -B acquisition/test_sweep_balance.py` for the [planned checks](SweepBalancePlan.md). The test reconstructs planar vectors, checks all 32 rounding corners per material, and compares with the original signed entries using independent lamp indexing. Additional synthetic controls exercise the existing scoring path at the tie threshold. The entries share a single weather pair. The calculation assumes continuous frost and does not address missing lamps or site-specific weights.

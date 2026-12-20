# Reference arithmetic left every registration decision intact

The [paired comparison](Results.md) found that a small spatial shift could erase the fitted table’s lead. Could the arithmetic used to generate the reference explain such a delicate ranking? **All six primary decisions survived every allowed component perturbation of at most 10⁻¹².** This covers both channels at eight seconds, with a single shared translation up to 2.5 mm per axis.

We used the [protocol published before the substitution](https://github.com/yuanrui3/rain-and-salt-research/blob/f14c83251c4ddcbb7a7af5761214fc3218739ded/shift/ReferenceCheck.md). Both implementations evaluated the same synthetic state arrays. The table, network, omission control and predictions were fixed throughout.

## Two different checks

**Changing the implementation.** Replacing scalar evaluation with vector evaluation changed 216 of 540 exact interval endpoints across the three standard radii. No endpoint changed sign or printed value at the original precision. The largest absolute change in an interval endpoint, including the crossing checks, was below 1.34 × 10⁻¹⁸. The largest component disagreement in the reference arrays was below 3.61 × 10⁻¹⁶.

**Bounding all allowed errors.** For each comparison, the largest possible movement of either interval endpoint is bounded by four times the component tolerance times the site average of the absolute component differences between predicted responses, summed over channels within the scored vector. This bound applies even if the maximizing translation moves. It certified all 270 interval decisions, all 28 finite crossing brackets and every remaining tie or preference through one grid spacing. Both implementations produced identical brackets.

Thus errors in the reference values within this tolerance cannot account for the ranking sensitivity. Uncertainty in *where* the reference is sampled remains consequential. The result depends on the frozen predictions, linear interpolation of components and squared loss. It does not establish stability to model refitting, physical calibration error or alternative reference physics.

## Reproduce

From the repository root run the [original checks](Results.md#verification), followed by

```sh
python -B shift/test_precision.py
python -B shift/precision.py
python -B shift/test_precision_report.py
```

The [records](precision.txt) give the scalar and vector brackets in units of 2⁻²⁰ of a spacing. The three decision columns cover radii 0, ¼ and 1. Each change count compares six endpoints per row at those radii. The last three columns give the largest endpoint difference including bracket checks, the largest component error at that time and channel, and the bound on endpoint movement. We compared exact fractions before rounding for display.

The [calculation](precision.py) checks both targets by direct sampling and by a second integer calculation. [Manufactured examples](test_precision.py) attain the factor four and include a crossing that actually changes. The archived numerical differences describe this CPU run. A different math library could change low bits or the number of exact differences. The release checks the recorded output strictly. If it differs, inspect the numerical discrepancies and certificates separately.

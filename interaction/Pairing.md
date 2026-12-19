# What does matching by treatment lose?

## Scope and provenance

This is an exploratory audit. We read the published table before specifying the arithmetic below. We fix the analysis before computing reassignment results. No predictor is fitted or selected. There are no game measurements here.

Source for the data and design is J.-C. Gallet, F. Domine and M. Dumont, [Measuring the specific surface area of wet snow using 1310 nm reflectance](https://doi.org/10.5194/tc-8-1139-2014), The Cryosphere 8, 1139–1148 (2014), [§2 and Table 1, p. 1142](https://tc.copernicus.org/articles/8/1139/2014/tc-8-1139-2014.pdf#page=4). © Authors 2014, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). The planned extract retains the numeric suffix of each core identifier, heating minutes, both reflectances and the published difference as integers in units of 0.0001. The reassignment test is our own.

In six heating experiments the authors measured two cores per experiment, each wet and then refrozen. They used separate material for density and liquid water content and assigned those readings to both cores. These covariates identify a shared preparation in the table. They do not tell the two cores apart. The authors preserved core identity. We deliberately remove it to test what an evaluator could still conclude.

## Fixed arithmetic

Use all 12 wet and frozen endpoint pairs in printed row order. Treat heating duration as a key **only within this table** after checking the six distinct durations each occur twice on consecutive rows. Never match across experiments. Use frozen minus wet. Recompute from endpoints, since the printed difference column does not always agree with subtraction. For example the first pair gives 0.0026 versus 0.0030. Report all mismatches. Do not infer which underlying measurement or transcription is correct.

Enumerate every independent keep or swap of the frozen readings within each experiment. Report the value under preserved identity and the minimum and maximum over all assignments for

- mean signed change,
- mean absolute change,
- counts of positive, negative and zero changes,
- counts whose sign is strictly positive or strictly negative even allowing half a printed unit of rounding per endpoint.

Use exact arithmetic. A difference of one printed unit can touch zero under this closed rounding allowance. These bounds cover display precision alone. They do not establish physical significance. Repeat the analysis excluding the **entire** preparation containing cen_8, singled out in the source's discussion of Figure 4. Keep the full calculation primary. Do not discard individual cores.

Check the signed sum against the difference of the marginal totals and the absolute extremes against sorted and oppositely sorted matches per preparation. Check all remaining extrema by adding independent per-preparation extrema. Preserve ties. Assignment counts describe possibilities, without a probability model. Do not treat them as independent replicates.

## Interpretation

If a statistic varies, retaining only the unordered measurements and preparation identifiers cannot generally recover that statistic. Invariance of a mean cannot establish local fidelity. If no range remains for a statistic, report that negative result. This is a paired optical measurement at one infrared wavelength. It cannot validate local visible normals, surface roughness, a weather reversal or a time-dependent cooling prediction.

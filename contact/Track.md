# Can a fixed offset reconcile two track depth measurements?

## Design and scope

Exploratory analysis of published summaries. We read the table before fixing these calculations. The source study investigates measurement methods and tire pressure. Our question concerns the reference used to score changes in a simulation. None of the reported values comes from the game.

Source is Jernej Poteko, Ludwig Volk and Patrick Ole Noack, [Comparison of measurement methods for determining the track depth of tractors](https://doi.org/10.15150/lt.2023.3285), LANDTECHNIK 78(1), [Table 3, p. 18](https://www.agricultural-engineering.eu/landtechnik/article/download/3285/3727/3735#page=9). © Authors 2023, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Retain only the pressure labels and seven depth columns from this table. Convert centimetres to integer millimetres. Use the published summaries as printed. No individual readings are available in this table.

Use the complete second campaign at 4 km/h. Keep all four tire pressures in ascending order. Compare the manual depth with all three ultrasonic averaging radii and all three height ranges from the aerial surface model. Use the authors' manual reference for this comparison, without assuming it is a noise-free surface height.

## Endpoint and response checks

For each alternative reading s and manual reference r use residual e = s − r at each pressure. Report mean absolute endpoint difference across four settings. For all six unordered pressure pairs define each method's response as depth at the higher pressure minus depth at the lower pressure. Report both responses and their difference, mean and maximum absolute response discrepancy, and counts of same strict sign, opposite strict sign and either tied. Use equal weights. Do not treat pairs sharing a setting as independent.

As a sensitivity check for printed precision alone, allow ±0.5 mm per displayed depth. A depth difference of exactly 1 mm can touch zero. Report opposite signs that stay strictly opposite throughout those intervals. Do not infer statistical significance from any sign comparison.

## What can a constant calibration change?

For each alternative report the constant to subtract from every setting to minimize the worst absolute endpoint discrepancy, the remaining worst error, and the smallest possible worst error if all printed endpoints can vary within the rounding allowance. The last quantity is an optimistic consistency check, not an estimate of measurement noise.

The fitted offset is the midpoint of the minimum and maximum residual. Their half-range is the minimax error. Each residual can move by 1 mm in either direction under rounding. Check the optimistic error by finding the least enlargement that makes all four residual intervals intersect. Treat each method separately. No claim of one joint rounding realization across different methods.

Verify the offset and worst error independently by searching the half-millimetre grid between the extreme residuals. Check the change discrepancies directly and by residual subtraction. Confirm their invariance to the fitted offset and that the largest absolute discrepancy equals twice the minimax error. If a fixed offset suffices within printed precision, retain that result. A failure rules out only an exact translation of these printed summaries under the stated allowance. It cannot apportion discrepancies to footprint, timing, site selection, noise or physical recovery.

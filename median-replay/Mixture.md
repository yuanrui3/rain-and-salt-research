# When the forecast mix reverses the comparison

The [registered study](Results.md) gives each forecast equal weight. At −2 °C the equal blend had lower RMS in both channels. At −3 and −4 °C the midpoint heat did better. How common would the mildest forecast have to be to reverse the average? This is a retrospective calculation from the reported rows. No new pond simulation or weather data enters it.

Let A, B and C be the **squared** RMS of the equal blend minus the squared RMS of the median heat, at −2, −3 and −4 °C respectively. For each channel A < 0 < B < C. Suppose −2 °C has weight x. Let D denote the average of B and C within the remaining mass. The median has smaller mean squared error when x A + (1−x) D > 0. The break-even value is D/(D−A). RMS gives the same ordering because the square root is increasing. Averaging RMS directly would answer a different question.

| Channel | Rest at −3 °C | Rest at −4 °C | Rest split equally | Minimum TV from thirds |
| --- | --- | --- | --- | --- |
| Normal chord | 94.86% | 99.32% | 98.80% | 61.5% |
| Roughness | 94.86% | 99.38% | 98.89% | 61.5% |

The first three columns are break-even weights for −2 °C. The last column gives the smallest probability mass that must be reassigned from equal thirds to reach a tie. TV is half the sum of the absolute probability changes. For any smaller change, the median still wins for that channel. Read these thresholds as rounded values. The enclosures for the last column appear below.

## Where the nearest tie lies

Moving probability from C to A reduces the margin most per unit moved. Exhausting the original third at C leaves (2A+B)/3, still positive in both channels. Moving more probability from B to A reaches the tie at weights (B/(B−A), −A/(B−A), 0). The distance is therefore B/(B−A) − 1/3. No other reassignment with that budget can do better. Each unit gained contributes at least A and each unit removed can cost at most C up to the first third, then at most B.

The two channels can also disagree. Assign 98.84% to −2 °C and 0.58% to each other forecast. The equal blend wins for normals and the median wins for roughness. This example was chosen after seeing the thresholds. Nothing here estimates the frequency of that mixture in play.

## Resolution

The [calculation](mixture.py) uses rational arithmetic, half a unit of the last reported RMS digit and the [prior cut-width bound](../return-risk/Results.md). Each squared score is widened by four times that width for normals or once for roughness. The threshold increases with both A and D, so the lower and upper ends can be evaluated directly. The TV enclosures as percentages lie inside [61.522, 61.524] and [61.524, 61.526] respectively. These intervals cover reporting precision and cut locations only. They exclude floating-point evaluation error. We compare signs here, without the original decision margin of 10⁻¹² in RMS. The decoder, heat distribution within each forecast and observation grid stay fixed. Forecast selection based on hidden heat would require a different analysis.

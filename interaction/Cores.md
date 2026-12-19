# The mean survives losing the core labels

Two wet snow cores from the same preparation reflected 0.2936 and 0.4321 of the incident light at 1310 nm. With the published identities, refreezing changed these readings by +0.0078 and +0.0249. Exchange just the two frozen readings and the changes become +0.1634 and −0.1307. Both assignments give the same average. Only the first follows each core.

## Data and limits

[Source, attribution and analysis plan](Pairing.md) · [Transcribed fields](cores.csv) · [Calculation](pairing.py) · [Exact results](pairing.txt)

The CSV adapts Table 1 from J.-C. Gallet, F. Domine and M. Dumont, [Measuring the specific surface area of wet snow using 1310 nm reflectance](https://doi.org/10.5194/tc-8-1139-2014), © Authors 2014, [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). We shortened core identifiers to their numeric suffix, retained minutes and scaled reflectances and differences by 10,000. Two printed differences disagree with subtraction of displayed endpoints. Core 1 gives 26 versus 30 printed, core 12 gives 95 versus 90. Both gaps exceed the rounding allowance of one unit for the endpoints plus half a unit for the difference. All results use the displayed endpoints. No raw reading was corrected.

The example uses cores 7 and 8. The authors flagged core 8 in Figure 4 and discuss water redistribution at high liquid content. We retain all cores and separately remove this entire preparation. No core is treated as a new snowfall.

## What can be recovered without the labels?

| Quantity | 12 cores, known | 64 possible assignments | 10 cores, known | 32 possible assignments |
|---|---:|---:|---:|---:|
| Mean change | 0.005892 | 0.005892 throughout | 0.00380 | 0.00380 throughout |
| Mean absolute change | 0.005942 | 0.005942 to 0.045375 | 0.00386 | 0.00386 to 0.02504 |
| Increases | 10 | 6 to 10 | 8 | 5 to 8 |
| Decreases | 1 | 1 to 6 | 1 | 1 to 5 |
| Ties | 1 | 0 to 1 | 1 | 0 to 1 |

The strict counts after allowing for endpoint rounding match the increase and decrease counts in both analyses. That check says nothing about instrument noise. Each range is sharp for its row. Different rows can reach their extremes under different assignments.

The signed sum subtracts two totals, so exchanging readings cannot change it. The absolute sum behaves differently. For two sorted wet readings x ≤ y and frozen readings u ≤ v, crossing the matches adds twice the length of the overlap of [x,y] and [u,v] to the absolute sum. The ordered match therefore attains the lower bound within each preparation. The published identities happen to attain that bound here. Sorting by brightness cannot establish correspondence on a new surface.

For an engine test, retain a fixed site identifier and a registration check independent of brightness. Report local changes before spatial averaging. When identity is uncertain, bound the local statistic over admissible matches or restrict the claim to a group mean. This exploratory audit tests correspondence using measured infrared data. It supplies neither a visible shading target nor a validation of the physical model.

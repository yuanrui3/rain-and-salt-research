# A change of lighting can change the direction of the result

[Design](LampCohortPlan.md) · [All lamps](lamp-cohort.txt) · [Calculation](lamp_cohort.py) · [Independent scalar check](test_lamp_cohort.py)

From 11 to 12 seconds, the [mean roughness contrast](BoundaryCohort.md) between two orders of a wash and a stamp rose as shared coverage shrank, yet fell on the same sites. We tested whether the same reversal reached reflected light. It did under the equal mixture of twelve lamps in all 201 material phases. Individual lamps gave very different results.

| Lighting | Phases with rising shared mean and falling retained mean | Of these, no retained site increased | Phases with rising mean over all sites |
| --- | ---: | ---: | ---: |
| Lamp 4, −8° | 0 | 0 | 201 |
| Lamp 6, 25° | 0 | 0 | 0 |
| Lamp 7, 37° | 201 | 201 | 0 |
| Lamp 10, 38° at azimuth −90° | 201 | 201 | 0 |
| Equal mixture | 201 | 0 | 0 |

Only lamps 7 and 10 gave the reversal in every phase when used alone. No lighting condition produced the opposite reversal. The full results include all twelve directions, ties and both clear controls. The mixture combines light intensities before taking the absolute difference between histories. It therefore need not reproduce an average of the individual decisions.

At phase 100 under the mixture, selecting the 56 surviving sites from the original 110 increased the earlier mean by 0.00494421. The subsequent change on those sites was −0.00026730. Together they gave a rise of 0.00467690. Nine retained sites increased individually. The mean across all 221 sites fell by 0.00035422.

These are scalar lighting calculations with fixed sites and a vertical view. We used the [same twelve probes](../area-average/Lighting.md) as the [storm comparison](../area-average/StormResults.md). That experiment moved an update within fixed weather and held reference coverage constant across schedules. Here physical time advances and the shared set changes. Neither calculation measures what a player can see. [How much can the lamp weights move?](LampCohortShift.md)

# Saving before an optional heat pulse

The [protocol](Plan.md) compares the original save with a pulse added immediately after loading. Counts describe changes of canonical symbols. No shading errors were evaluated.

| Criterion | Minimum records | Shared bytes | Fits | Largest count on original | Violating combinations on original |
| --- | --- | --- | --- | --- | --- |
| original | 2,218 | 8,868 | yes | 1 | 0 |
| separate | 2,781 | 11,120 | yes | 2 | 1,690 |
| paired | 7,922 | 31,684 | yes | 3 | 24,968 |

Superimposing the original boundaries and their positive shifted copies yields 4,196 records for the separate condition. The liquid capacity is 45,247 records with two bytes per cell.

Records and cells start at zero. Keys give the magnitude of the negative temperature in °C and the ten-second observation index. Separate keys add 0 for no pulse or 1 for a pulse.

First separate violation on the original grid in record 0, key (3, 382, 1), cells 18627 and 1044718.

First paired violation on the original grid in record 0, key (3, 382), cells 18627 and 364122.

Paired success would suffice for the [majority argument](README.md) for a fixed readout of the two symbols. Failure need not imply a change in that readout. The test covers one constructed intervention and the sampled times only.

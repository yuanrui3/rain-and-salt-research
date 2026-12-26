# Saving a pond before the forecast is known

The [protocol](Plan.md) reserves 45,247 liquid codes. A mismatch counts once at a timestamp even if both material inputs differ. Each guarantee covers every initial heat in [0,1] and all three constant forecasts over 721 observations.

| Air (°C) | Raw paths | Grouped paths | Raw cuts with multiple changes | Grouped cuts with multiple times | High precision checks |
| --- | --- | --- | --- | --- | --- |
| −2 | 73333 | 63613 | 0 | 0 | 0 |
| −3 | 95333 | 86748 | 0 | 0 | 0 |
| −4 | 102660 | 92673 | 0 | 0 | 0 |

The joint path has 243,032 classes. At 0 cuts more than one forecast changes. The high precision column counts byte evaluations rechecked near a rounding boundary.

## Saving with the forecast supplied in advance

| Air (°C) | Radius | Packing bound | Reachable minimum |
| --- | --- | --- | --- |
| −2 | 0 | 63,613 | 63,613 |
| −3 | 0 | 86,748 | 86,748 |
| −4 | 0 | 92,673 | 92,673 |
| −2 | 1 | 21,205 | 21,205 |
| −3 | 1 | 28,916 | 28,916 |
| −4 | 1 | 30,891 | 30,891 |
| −2 | 2 | 12,723 | 12,723 |
| −3 | 2 | 17,350 | 17,350 |
| −4 | 2 | 18,535 | 18,535 |

## How many liquid codes are required?

The informed encoder can reuse indices across forecasts. Its column takes the largest of the three reachable minima. All other columns use the same save regardless of the realized forecast. The packing bound applies even to arbitrary outputs. Separate and common columns are minima for their respective reachable decoders.

| Radius | Informed | Shared packing bound | Separate heats | Common heat | Arbitrary output |
| --- | --- | --- | --- | --- | --- |
| 0 | 92,673 | 243,032 | 243,032 | 243,032 | impossible |
| 1 | 30,891 | 48,963 | 48,963 | 51,574 | impossible |
| 2 | 18,535 | 25,492 | 25,492 | 27,217 | feasible |

First tested radius that fits the informed encoder **1**, separate heats **2**, common heat **2**. “None” means no tested radius fits that construction.

All counts describe synthetic material symbols. They exclude table storage, computation and visual sensitivity. A one-timestamp error can change the symbol by more than one byte level. The three forecasts do not cover weather changes during the event.

# The two-reading result depends on how far error can move

The [15 then 5 sequence](AnchorShort.md) separated all tested target levels when error could change by one code per reading. With the same readings and the same error magnitude bound, letting error move by two codes for a level change above four restored **540 conflicts in the first bank and 433 in the second**. The sequence still left fewer conflicts than its reversal. Neither direction gave universal separation.

| Calibration order | First bank, fixed | First bank, distance | Second bank, fixed | Second bank, distance |
|---|---:|---:|---:|---:|
| 15, 5 | 0 | 540 | 0 | 433 |
| 5, 15 | 268 | 1,465 | 329 | 1,274 |
| 5, 13 | 238 | 953 | 179 | 823 |
| 13, 5 | 470 | 1,501 | 393 | 1,255 |

Counts sum the neural and analytic materials. A conflict is a combination of phase, material, neighboring sites and distinct target levels admitting a shared transcript. One ambiguous neighborhood can contribute several conflicts. The phase ranges are 100–260 and 261–388. Both were previously inspected.

All four orders begin with a jump larger than four. Under the distance rule that transition places no further constraint on errors already bounded by one. The final change depends on the candidate's unknown target level. We allowed the two worlds different limits on that step and did not give the decoder elapsed time. Reachable error pairs and direct enumeration of reading triples agreed. An [unequal-limit check](GapUnequal.md) explains why the last transition is special. Every fixed-limit conflict survived the relaxed rule and every relaxed conflict also survived independent errors.

The threshold of four is a sensitivity choice. No measured drift or motion data support a specific timing law. We did not choose a new order after this comparison. See the [plan](AnchorTravelPlan.md), [two checks](anchor_travel.py) and [per-material counts](anchor-travel.txt).

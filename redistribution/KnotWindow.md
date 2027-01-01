# A middle-hour pulse can be impossible at the station

The [fixed-total example](PulseUnion.md) uses arbitrary hourly **depths**. Consider an input convention with one station **rate** per hour. Between knots the rate is linear. For any three successive full hours with nonnegative knot rates k₀ through k₃, the trapezoids obey

    P₁ + P₃ − P₂ = (k₀ + k₃)/2 ≥ 0.

In particular (0,16,0) mm is impossible at any nonnegative starting rate. So is the entire normalized middle family here, since P₂ exceeds 10 while the two outer depths sum to less than 2. With a supplied starting rate the unique possible continuation is kᵢ = 2Pᵢ − kᵢ₋₁. Check nonnegativity and quantization in station units before scaling. A positive site multiplier does not alter the inequality. Suppose we also use one member's station rate path across all sites with fixed per-site scales. Specifying independent simultaneous rain shapes for A and B therefore fails a second condition. The two-site calculation is a decision example, not replayable station data.

## A separate witness using a final pulse

Take one optional trip and one station path at scale one. With |b| ≤ 2, set u = max(−b,0), v = max(b,0), and s = 16/(16+2|b|). Take hourly rates 2s(0,u,v,16) in mm/h. Their trapezoids give depths s(u,u+v,16+v) totalling 16. This construction changes the storm itself. Only the last depth can exceed the 10 mm hourly intake. Starting from 43 with no previous runoff, storage stays below 59.4, and final soil is at least 43r³ + 10r > 50 for either retention in the earlier example. Success therefore requires the last depth to be at most 15. On the early side that means 256 ≤ 240 + 30|b|. On the late side it means 256 + 16b ≤ 240 + 30b. The closed success sets are [−2,−8/15] and [8/7,2] in the continuous construction.

| Correction | Station rates in mm/h | Depths in mm | Runoff in mm |
| --- | --- | --- | --- |
| −8/7 | 0, 2, 0, 28 | 1, 1, 14 | 4 |
| −8/15 | 0, 1, 0, 30 | 0.5, 0.5, 15 | 5 |
| 0 | 0, 0, 0, 32 | 0, 0, 16 | 6 |
| 8/7 | 0, 0, 2, 28 | 0, 1, 15 | 5 |

Those four sequences are exact integer micrometre-per-hour inputs. Many intervening real-valued corrections are not. Even this finite subset has two successful sides and a failing center. Filling the gap would choose the visit at zero instead of home, losing one score unit on the stated utility scale. The two-site losses and minimax cutoffs do not transfer.

The [rate-resolved calculation](KnotIntake.md) tests whether this split survives a change in intake convention.

## Reproduction

Run from the repository root with assertions enabled.

* `python3 -B redistribution/knot_window_hand.py`
* `python3 -B redistribution/knot_intake_hand.py`
* `python3 -B redistribution/intake_cone_hand.py`
* `python3 -B redistribution/test_intake_cone.py`
* `python3 -B redistribution/test_knot_intake.py`

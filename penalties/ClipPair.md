# When does changing exposure reverse the comparison?

With independent update times, the higher penalty had a small advantage in linear light. Its RMS contrast error was lower by **0.00463 millionths**. When the histories always updated at opposite times, the lower penalty won even in linear light. With gain 64 and a ceiling, the lower penalty won under every pairing. The coarse solver had the smallest error in both readouts throughout.

These are the [same 164 synthetic weather pairs](ClipTransfer.md) under eight lamps at 15°. We changed only which early or late update from the wet-first history was compared with which update from the dry-first history. Each history still used each time half the time. No predictor was refitted.

## RMS error in the effect of weather order

Values are in millionths of the original signal. For gain 64 we capped each endpoint at 1/64 before differencing. Each combination of times contains 20,992 pair, site and lamp cells. We averaged squares before taking the square root.

| Readout | Weight | Matched | Independent | Opposite |
|---|---|---:|---:|---:|
| Linear | Higher | 329.458 | 364.303 | 396.094 |
| Linear | Lower | 333.157 | 364.307 | 392.996 |
| Linear | Coarse solver | 262.145 | 262.145 | 262.145 |
| Gain 64 | Higher | 195.354 | 198.894 | 202.372 |
| Gain 64 | Lower | 183.588 | 187.472 | 191.277 |
| Gain 64 | Coarse solver | 134.748 | 134.748 | 134.748 |

Let q be the probability that the two times differ. The two matched combinations each have probability (1 − q)/2, and the two crossed combinations each have probability q/2. Independence gives q = 1/2. Mean squared error is affine in q. The difference between the two methods in linear light crosses zero at **q ≈ 0.500688834**. Below that crossing, the two readouts favor different fitted models. Above it both favor the lower penalty. Exactly at the crossing the linear scores tie. The three reported columns retain their order under the 10⁻¹⁰ RMS tie rule.

## Why only pairing matters here

For one cell, write w and d for the late minus early changes in the wet-first and dry-first predictions. The analytic target is the same under both times. Expanding the four squares shows that opposite minus matched mean squared error equals the average of w d. Pairing therefore changes the score through the product of the two histories’ responses to timing. A constant prediction has zero change under this operation.

[Plan](ClipPairPlan.md) · [Calculation](clip_pair.py) · [Independent check](test_clip_pair.py). Run `python -B penalties/clip_pair.py` to see all four mean squares in early/early, early/late, late/early and late/late order, followed by the three RMS scores. The initial 0 denotes linear light. The exact fraction refers to the computed binary64 inputs. Run `python -B penalties/test_clip_pair.py` for a separate material and lighting calculation.

The comparison is retrospective. The small edge at independence does not establish visual importance or performance on new weather.

[Sweeping exposure](ClipRegion.md) finds eleven changes in ranking with independent update times.

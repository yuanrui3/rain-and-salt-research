# When missing rainfall timing changes a trip

A forcing ambiguity can matter for a decision before a time skip ends. We constructed this example after deriving [the terminal soil bound](Sensors.md). The threshold is illustrative. It is not a rule for mushroom biology.

## Noon on two possible days

Take the two infiltration rates in that example. Call the plus sign late and the minus sign early. Both give 0.5 mm/h at hours 0, 12 and 24, and both deliver 12 mm over the day. At hour 6 the rates are 5/16 and 11/16 respectively. Both forecast members are available at the start of the day.

For a constant rate of 0.5, total soil storage at noon is 99.6 − 12r mm, where r = exp(−1/4). During the first half-day the late input is everywhere at or below that rate and the early input is at or above it. Each differs from constant by 1.5 mm in accumulated magnitude. The exponential response weight for any first-half contribution lies between r and 1.

Consequently late storage is at most 99.6 − 13.5r and early storage is at least 99.6 − 12r + 1.5r. The elementary bounds 3/4 ≤ r ≤ 4/5 put these on opposite sides of 90 mm. [Integrating alternating polynomial bounds](noon.py) gives **88.939619 and 91.569162 mm** respectively, rounded to six decimals. The calculation bounds the exact solution of the reduced equations without using either trained model.

## A choice before the weather is known

One trip has a noon observation and a guaranteed return by hour 14, before sunset at hour 15. Assign +1 if storage reaches at least 90 mm at noon and −1 otherwise. Home pays zero and wins a tie. All other conditions are held true.

If either of two deterministic forecasts is supplied with equal frequency and is always correct, observing the hour-six forecast rate distinguishes which day it is. The mean payoff is 1/2 when the trip is taken only on the early day. Without that information a fixed decision has mean zero.

For an uncertain forecast, keep two ordered slots of weights 3/4 and 1/4. The action must be selected before learning which member will occur.

| Forecast issue | First slot | Second slot | Trip value | Best choice |
|---|---|---|---:|---|
| 1 | Late | Early | −1/2 | Home |
| 2 | Early | Late | +1/2 | Trip |

Assume each issue occurs half the time and the weights describe the actual conditional distribution. The two issue packets become identical if reduced to the fixed weights and start and noon rates. Even adding the end-of-day rates and daily totals cannot separate them. With no side information, any common probability p of taking the trip yields mean value (−p/2 + p/2)/2 = 0. Preserving the hour-six forecast separates the two issues and permits mean value 1/4. Thus the restricted policy loses **1/4 expected utility per issue** in this construction. It never gets to choose after observing realized weather.

Full-day quantities here are only a mathematical relaxation of the observation restriction. A predictor for a noon state should be tested on prefixes ending at noon. Giving it the entire issued curve through midnight can introduce dependence on inputs after the predicted state, even if those inputs were available as forecasts. The H1 full-curve comparison alone cannot validate causal rollout or a learned planning advantage.

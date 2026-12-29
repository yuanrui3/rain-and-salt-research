# A unit normal at every endpoint still gives a split verdict

**The blend lowered mean squared interaction error in all eight comparisons and raised mean interaction distance in all eight.** The choice of score changed the conclusion even when every endpoint normal had unit length. Both measures of endpoint error increased.

The [earlier comparison](MaterialChoice.md) found that averaging two interaction predictions lowered squared error. An average of unit normals can be shorter than one. We tested whether that loss of length explained the result.

## What we changed

At each forecast endpoint we evaluated both the analytic material and one fitted alternative. We added their normal vectors in the same tangent frame and divided the sum by its length. This gives the direction halfway between the two inputs. The shortest unnormalized average had length 0.999995 to six decimal places. No pair was antipodal.

We then formed the effect of idling with defrost versus parking by subtracting the two normals. We subtracted the cold-first effect from the wet-first effect to obtain the interaction. Neither difference was normalized. We scored each against the corresponding difference of analytic normals on replay states.

The table reports changes from using only the analytic material on the **same forecast**, multiplied by one million. A minus sign means lower error. Squared error averages squared vector lengths. Distance averages lengths directly. Each row covers 512 synthetic training nights with fold-excluded predictions at 64 registered sites per night. The same nights recur across rows. WeatherFlag supplies weather and order. Combined adds four bits of arrival frost.

| Replay | Forecast | Alternative | Endpoint squared | Action squared | Interaction squared | Interaction distance |
|---|---|---|---:|---:|---:|---:|
| 2 s | WeatherFlag | Table | +0.462 | −0.500 | −0.762 | +10.728 |
| 2 s | WeatherFlag | Neural | +0.321 | −0.660 | −1.457 | +12.790 |
| 2 s | Combined | Table | +0.450 | −0.373 | −0.604 | +15.550 |
| 2 s | Combined | Neural | +0.455 | −0.264 | −0.434 | +44.128 |
| 10 s | WeatherFlag | Table | +0.453 | −0.515 | −0.843 | +10.050 |
| 10 s | WeatherFlag | Neural | +0.312 | −0.674 | −1.566 | +13.553 |
| 10 s | Combined | Table | +0.434 | −0.417 | −0.656 | +12.030 |
| 10 s | Combined | Neural | +0.439 | −0.302 | −0.499 | +40.156 |

Action error showed the same split as interaction error. Mean endpoint and action distances rose in every row. The [squared scores](unit-blend.txt) and [mean distances](unit-distance.txt) include the raw average, the unit blend and the fitted material alone.

## Why two scores can disagree

For a nonnegative miss distance, its mean square equals its variance plus its squared mean. Here the mean interaction distance rose while the mean square fell. The spread of miss distances therefore fell enough to offset the rise in their squared mean. These averages do not tell us how many individual sites improved or which image a viewer would prefer.

The deterministic blend changes the endpoints. It lies outside the earlier bounds for randomly selecting one of two materials with equal probability. Evaluating both materials also adds work. This diagnostic establishes neither a rendering speedup nor a gain on new weather.

## Reproduction

The [primary protocol](UnitPlan.md) preceded scoring the unit blend. We specified the [mean-distance check](DistancePlan.md) after seeing its squared scores. Both reuse the earlier forecasts and calibration. A rotation through half the angle checks the unit directions. A separate calculation groups differences by weather order first. The original fitted and midpoint results anchor the numerical comparison.

Run these commands at the repository root with NumPy and assertions enabled.

    python -B cancellation/test_unit_blend.py
    python -B cancellation/unit_blend.py
    python -B cancellation/unit_distance.py
    python -B cancellation/check_unit_text.py

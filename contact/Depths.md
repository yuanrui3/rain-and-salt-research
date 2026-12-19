# Matching average track depth can miss the response to pressure

At 0.7 and 1.8 bar, the manual depths differed by 25 mm. The ultrasonic measurements averaged within 0.5 m differed by 1 mm. Adding a constant to every ultrasonic reading leaves that 24 mm discrepancy unchanged.

[Design and data attribution](Track.md) · [Calculation](track.py) · [All pressure pairs and offsets](track.txt)

## Four settings and six pressure pairs

The [original field study](https://doi.org/10.15150/lt.2023.3285) compared several ways of measuring a tractor track. We use the second campaign at 4 km/h. Endpoint discrepancy averages the absolute difference from the manual depth across the four pressure settings. Response discrepancy compares the change in depth between settings, averaged in absolute value over all six pairs.

| Alternative depth | Endpoint discrepancy (mm) | Response discrepancy (mm) | Opposite signs, printed / strict | Least worst error after offset (mm) | Allowing rounding (mm) |
|---|---:|---:|---:|---:|---:|
| Ultrasound, 0.5 m | 41.50 | 13.67 | 1 / 1 | 12 | 11 |
| Ultrasound, 1 m | 39.75 | 14.17 | 1 / 1 | 11.5 | 10.5 |
| Ultrasound, 3 m | 39.25 | 14.50 | 1 / 0 | 11.5 | 10.5 |
| Aerial, full range | 58.25 | 17.17 | 2 / 2 | 17 | 16 |
| Aerial, 95th minus 5th percentile | 10.75 | 14.50 | 1 / 0 | 12 | 11 |
| Aerial, 90th minus 10th percentile | 11.25 | 16.50 | 1 / 0 | 13.5 | 12.5 |

The aerial 95th to 5th percentile range came closest on the four endpoints. The shortest ultrasonic averaging radius came closest on the six changes. Neither comparison establishes a preferred instrument. The two percentile methods each tied once where the manual values differed. Of seven opposite signs, four remained strictly opposite after allowing half a millimetre of rounding at each endpoint. The 36 comparisons reuse the same four manual depths. They are not independent trials.

## Why an offset cannot settle the discrepancy

For the shortest ultrasonic radius, the differences from the manual readings range from −56 to −32 mm. Adding 44 mm balances the two extremes but leaves a 12 mm discrepancy at each. Even granting every displayed endpoint its most favourable rounding adjustment leaves at least 11 mm. All six methods retain a nonzero worst discrepancy under that test.

These are differences between published summaries. Display precision does not bound field variability or instrument uncertainty. In particular, an opposite ordering of two printed means does not show a statistically resolved reversal. For a simulation, compare the same spatial statistic over the same support at the same delay after release. Agreement on a broad height range cannot establish where the tire touched or how quickly the soil rebounded.

Run `python contact/track.py` from the repository root. Only selected depth values and pressure labels from Poteko, Volk and Noack (2023), Table 3, are used in the code, converted to millimetres. © Authors 2023, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The contrasts and offset checks are our own.

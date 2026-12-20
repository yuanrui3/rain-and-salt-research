# Eight ties despite uncertain probe placement

**Checking which intervals each measurement could hide settled eight of the nine open comparisons.** The two tests based on diameters had left them unresolved. The one remaining comparison concerns a probe centred at +2 cm.

[Protocol published before evaluation](https://github.com/yuanrui3/rain-and-salt-research/blob/82e4f7b9f23ccc6f7ea51d166c5f648705588f63/contact/EndpointCover.md) · [Nine records](cover.txt) · [Original slope results](SlopeResults.md)

## What a tie means

We compare the best achievable worst-case RMS error in the stamp's effect on a synthetic roughness map. All nine cases have zero additive measurement error. Each probe averages nine sites and may be displaced horizontally by one centimetre. **Moved** retains a depth difference and permits separate displacements at the two readings. **Change** uses the same displacement for both readings. **Final** keeps just the second reading.

For example, at −1 cm there are four distinct segments of possible history pairs under Moved and two under Final. Yet every interval Moved can hide fits inside some interval Final can hide. The reverse also holds. Each changing roughness value moves monotonically along this path, so the largest separation of endpoint maps must agree. Thus the two measurements have the same worst-case error even though the segment counts differ. A tie cannot establish that individual probe readings are interchangeable.

## Results

The diameter is the largest parameter separation that can give a common reading. It is identical for the two designs in each row. The two coverage columns ask whether every interval under the second named design fits in some interval of the first. Segment counts include the diagonal.

| Centre | Other | Diameter | Moved segments | Other segments | Moved covers other | Other covers Moved | Decision |
|---:|---|---:|---:|---:|---|---|---|
| 0 | Change | 9/10 | 7 | 7 | yes | yes | Tie |
| 1 | Change | 9/10 | 7 | 7 | yes | yes | Tie |
| -6 | Final | 8/9 | 2 | 2 | yes | yes | Tie |
| -5 | Final | 8/9 | 2 | 2 | yes | yes | Tie |
| -4 | Final | 8/9 | 2 | 2 | yes | yes | Tie |
| -3 | Final | 8/9 | 2 | 2 | yes | yes | Tie |
| -2 | Final | 8/9 | 2 | 2 | yes | yes | Tie |
| -1 | Final | 8/9 | 4 | 2 | yes | yes | Tie |
| 2 | Final | 56/81 | 5 | 2 | yes | no | Unresolved |

Each pair below is feasible for Moved. No feasible interval of the other design contains it.

* Final at 2 cm leaves [45/1258, 218/629] uncovered.

This example shows why the last comparison remains open. For Final, the [two endpoint parameters](EndpointCover.md) either coincide or satisfy b = 1/6 + 27a/10, with a between 0 and 25/81. At a = 45/1258 the second endpoint on that line falls short of 218/629. Starting earlier cannot help because the line rises. The presence of an extra interval under Moved establishes neither a larger maximum error nor a tie.

Across the original 312 comparisons, the three rules together now certify 149 ties and 162 strict orderings. These are consequences of one known analytic material and a predictor allowed to return any signed response vector. A predictor constrained to a physically possible history may behave differently.

A [subsequent argument](LastInterval.md) combines the five segments at +2 cm with a bound on how quickly roughness can change. The table above records the coverage test alone.

## Reproduction

Run `python -B contact/cover_report.py` from the repository root and compare with [cover.txt](cover.txt). Each row gives centre, comparison design, diameter, segment counts, two coverage flags, decision and any uncovered endpoints. The [calculation](cover_report.py) uses rational vertices. Run `python -B contact/verify_cover.py` for the [independent elimination check](verify_cover.py) using the event replay, `python -B contact/test_endpoint_cover.py` for invented controls and `python -B contact/test_cover_text.py` for the table.

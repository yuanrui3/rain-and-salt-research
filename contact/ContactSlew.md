# A calibration offset that changes over time

[Plan](ContactSlewPlan.md) · [Counts and thresholds](contact-slew.txt) · [Calculation](contact_slew.py) · [Independent propagation](test_contact_slew.py)

With final readings +14, −14 and 0 µm and residual allowance 1 µm per channel, a fixed offset [forces censoring](ContactBiasDecision.md). Could the last three true contrasts all be quiet if the offset drifts? The first reading requires a contrast offset of at least +2 µm. The next requires at most −2 µm. At 4 µm/s the offset can just meet both requirements. Any smaller speed still forces censoring. Here speed constrains the offset difference between channels. It does not constrain physical motion.

## A necessary and sufficient test

Let r be the per-channel residual allowance, B = 2(10 − r) and E = 2r in micrometres. For a final reading yᵢ, intersect [−B,B] with [yᵢ − 10 − E, yᵢ + 10 + E]. This gives every offset compatible with a true contrast in [−10,10]. With continuous calibration include the interval at second 1 given by [−B,B] intersected with [−E,E]. The identical baseline at second 0 can use the same offset. A free reset at second 6 removes the baseline constraint for this final test.

An empty interval forces censoring at every speed. Otherwise write the intervals as [aᵢ,bᵢ]. Divide the distance between each pair of intervals by the time between them. The largest such quotient is the minimum feasible speed. Necessity follows from the allowed change between any two seconds. For sufficiency, at speed s use

    offset(t) = maxᵢ (aᵢ − s |t − i|).

Each term changes by at most s per second, so the maximum does too. At each constrained second j the term indexed by j reaches aⱼ. The pairwise bounds keep every term at or below bⱼ. Clipping the whole path to [−B,B] maintains these properties. Intermediate readings impose no restriction because their true responses are free.

## What changes in the synthetic cases?

Each row counts forced censorings among 343 invented final triples.

| Calibration | Residual per channel | 0 µm/s | 0.5 µm/s | 1 µm/s | 2 µm/s | 4 µm/s | 40 µm/s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Continuous | 0 µm | 316 | 196 | 162 | 132 | 74 | 0 |
| Reset | 0 µm | 204 | 196 | 162 | 132 | 74 | 0 |
| Continuous or reset | 1 µm | 96 | 80 | 36 | 26 | 0 | 0 |

For every tested residual from 2 through 10 µm the grid counts were zero. With continuous calibration and zero residual, the triple (0, 0, 11) first permits a quiet ending at 1/11 µm/s. The offset has eleven seconds to travel from the last baseline to +1 µm. A reset removes that obstruction.

The eleven earlier synthetic records show **no intermediate thresholds**. Only the late-return record forces censoring at every speed. The other ten already permit a quiet ending with a constant offset. This does not establish a unique loss time. The separate [event and identity checks](Witness.md) remain necessary, and we have no measured calibration speed.

[What happens to the last resolved second?](ContactSlewDecision.md)

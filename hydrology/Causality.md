# A forecast can be available on time and still influence the wrong hour

The planning evaluation needs each physical prediction to depend only on forcing through the time being predicted. The entire forecast may be available at the start. That alone does not prevent an afternoon forecast change from altering the predicted noon soil state.

Use the [same initial conditions](Plan.md) and write z for the fraction of a day. Consider three net input rates in mm/h.

| History | Rate | Values at start, noon, end |
|---|---|---|
| A | 1/2 | 1/2, 1/2, 1/2 |
| B | 1/2 + max(0,2z−1)²/2 | 1/2, 1/2, 1 |
| C | 1/2 + z(2z−1)/2 | 1/2, 1/2, 1 |

A and B have identical inputs through noon, so their true noon soil states coincide. A and C are both quadratics. B and C are indistinguishable to a three-sample operator. C delivers half a millimetre less than A before noon. Its deficit is everywhere nonnegative over this interval. With the soil response weight between exp(−1/4) and 1, the true noon difference D between A and C satisfies

    0.5 exp(−1/4) ≤ D ≤ 0.5 mm.

For a deterministic predictor using only these three samples, let eA and eC be its absolute noon errors on those two quadratics. Let L be the absolute change in its noon prediction from A to B. By the triangle inequality,

    eA + L + eC ≥ D.

Thus an operator that closely fits both quadratics must respond at noon to the change after noon in B. Enforcing zero response forces error on at least one quadratic. Independently, predicting B and C alike costs at least D/2 on one of them. This does not imply a failure of an operator given the correct prefix integrals.

The inequality describes the limits of the input representation. In the [separate fitted check](Results.md), the measured L was about 0.44136 mm. This test cannot identify an advantage for a neural model. Rebuilding the forcing representation on the interval ending at the requested time prevents the suffix from entering, provided the predictor is also given the correct duration.

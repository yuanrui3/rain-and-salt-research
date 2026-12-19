# One frost reading can hide two different responses to defrost

**In 121 of 512 synthetic training pairs, reversing rain and cold left the same eight-bit arrival code but changed how the windshield responded to idling with automatic defrost.** A predictor that sees only that code and inputs shared by the two orders cannot get both responses right.

[Plan](Plan.md) · [Calculation](bound.py) · [Independent check](audit.py) · [All results](results.txt)

## An example

The first training night in the [two-second export](../finer.jsonl) gives the following values. We define the action response as frost after 180 seconds of idling with automatic defrost minus frost after 180 seconds parked. The values are dimensionless.

| Earlier weather | Arrival | Arrival code | Parked | Idling | Action response |
|---|---:|---:|---:|---:|---:|
| Rain then cold | 0.999959 | 255 | 0.999958 | 0.997983 | −0.001975 |
| Cold then rain | 0.999823 | 255 | 0.999972 | 0.972740 | −0.027231 |

The two responses differ by about 0.025256. A single answer for both orders must incur at least 0.012628 mean absolute error on this night, to the precision shown. This example was visible before the analysis. All training pairs contribute equally to the aggregate.

## Why the error has a lower bound

For b bits encode arrival intensity z as min(2^b − 1, floor(2^b z)). The predictor knows the common starting temperature, unordered past blocks, final weather and future forcing. It receives the action and the same surface coordinates in each order. It has no access to the order, branch ID, extra saved state or later observations. A collision means that both histories yield identical inputs for each action.

Let A and B be the true action responses under the two orders. A deterministic predictor must give both the same response C on a collision. The triangle inequality gives

    (‖A − C‖ + ‖B − C‖) / 2 ≥ ‖A − B‖ / 2.

The midpoint attains equality when responses are unconstrained. At distinct codes we count zero toward the bound. This best-case calculation even allows choosing a separate midpoint for each pair. It gives no predictor the ability to find those values at deployment.

We apply this inequality to frost, roughness and the change of a unit normal in a common tangent frame. We measure vector distance after subtracting normal changes. Each branch uses the same 64 locations on the [analytic surface](../interaction/README.md). The targets use simulated future states. Future values are absent from the hypothetical predictor inputs.

## Error that follows from the input restriction alone

All means below use 512 nights and the two-second simulation. The final three columns are lower bounds on mean response error. None is the measured performance of a fitted model.

| Arrival input | Paired codes equal | Highest bin among equal pairs | Frost | Roughness | Normal change |
|---|---:|---:|---:|---:|---:|
| No reading | 512 | — | 0.327513 | 0.148833 | 0.017285 |
| 8 bits | 121 | 116 | 0.032056 | 0.015660 | 0.001685 |
| 12 bits | 43 | 41 | 0.000953 | 0.000508 | 0.000047 |
| 16 bits | 7 | 5 | 0.000102 | 0.000055 | 0.000005 |
| Exact exported value | 0 | — | 0 | 0 | 0 |

Within the 121 eight-bit collisions alone the bounds are 0.135642, 0.066265 and 0.007131 respectively. All 121 also collide in the ten-second replay. Each scalar response gap exceeds its absolute change between replays and 1e-12. The all-night scalar bound changes to 0.038598 with the ten-second simulation. At 12 and 16 bits one extra pair collides in that replay. The two step sizes do not prove convergence.

The collision sets shrink as the binary partition gets finer. Supplying the actual order bit removes every within-pair collision by construction. The exact exported values also distinguish every pair here. Neither observation shows that a fine scalar is sufficient for a new storm. In particular, the test cannot separate the value of retaining the order from the value of saving more precise physical state. It uses a hypothetical encoding, one simulator and an invented surface. It gives no evidence that a game stores the wrong values, that players see these errors or that a neural model is required.

## Does this mean eight bits are insufficient?

**No such conclusion follows.** In a [post hoc check](Separation.md), we allowed the bin widths to depend on all the training arrival pairs. We found the minimum number of thresholds needed to tell the two members of every pair apart. The same thresholds must work across all nights in each row.

| Arrival inputs | Constraints | Minimum thresholds | Levels | Bits per reading |
|---|---:|---:|---:|---:|
| Two-second replay | 512 | 27 | 28 | 5 |
| Ten-second replay | 512 | 27 | 28 | 5 |
| Both replays combined | 1,024 | 28 | 29 | 5 |

The combined row imposes both sets of within-pair constraints. It does not require the same history to get the same code in the two replays. The [calculation](separate.py) checks a separating set and a matching lower bound using disjoint intervals. Run `python -B memory/separate.py` to reproduce the [counts](separation.txt).

Five bits suffice for these particular separations plus the shared threshold table. The table uses all paired arrival readings and could distinguish two very close values. Its sensitivity to measurement noise, applicability to other nights and effect on actual prediction remain unknown. The uniform-code bounds above are unchanged.

## Verification

The [forecast comparison](../forecast/Plan.md) specifies how to fit thresholds without access to each excluded pair and how to test the resulting action predictions.

From the package root run `python -B memory/bound.py` and `python -B memory/audit.py` with NumPy and assertions enabled. The first reads only the training prefix of the exports, tests bin boundaries and verifies the midpoint calculation. The second checks the published report using decimal inputs and 262,144 scalar surface evaluations. The zero-bit bound is half the [previous zero-interaction error](../interaction/results.txt). The two quantities differ because one averages error over the two action responses while the other scores their difference.

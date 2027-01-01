# Can a camera flag tell us what persisted?

Suppose the camera exposes only a disturbance flag. A persistent glass obstruction and intermittent glare can generate exactly the same flag sequence as intermittent obstruction and persistent glare. In our [synthetic experiment](CausePlan.md), the same history rule improves Brier loss in the first case and makes it worse in the second. The observation sequence alone cannot tell an evaluator which case applies.

| Synthetic environment | Current | Count fitted in A | Ordered fitted in A | Ordered with correct law | Ordered A misses | Ordered A false alarms after clearance |
|---|---:|---:|---:|---:|---:|---:|
| A, persistent obstruction | .10714 | .08281 | .07543 | .07543 | 3/16 | 7/64 |
| B, persistent nuisance | .10714 | .16798 | .18641 | .08931 | 9/16 | 13/64 |
| C, both independent over time | .10714 | .12296 | .13570 | .10714 | 9/16 | 7/64 |

The first four scores are stationary Brier losses. The last two are conditional error rates at a 1/2 threshold. Current misses no obstructions by construction and gives 1/4 false alarms at each clear step. The frozen ordered rule has false alarm rates (1/4, 1/16, 1/16, 1/16) in A and C and (1/4, 3/16, 3/16, 3/16) in B over four half-second samples starting at clearance. Its recovery average improves in every case even as it misses over half the obstructions in B and C. Selecting by recovery alone would hide these misses.

The count rule beats the ordered rule in B and C. The probability of qualifying for a clear interval is 1331/27648 in A and 81/1024 in B and C. Compare methods within each environment. The selected events can differ across environments even when the flag sequences look alike.

**Why the alarm rate drops.** A follow-up check over all 16 words shows that the ordered rule at this threshold simply requires two consecutive positive flags. The last obstruction forces the flag before clearance to be positive. At clearance the rule therefore has the same false alarm rate as current. A half second later it requires two consecutive nuisance positives. Those have probability (1/4)(1/4) in A and C and (1/4)(3/4) in B. The lower average comes entirely after the first clear sample.

## Why a longer history cannot guarantee an improvement

Couple A and B by exchanging the same two latent paths. The observed OR is identical at every step. Given any finite observed past, let h be the chance the persistent cause is on now. The other cause is independent with probability 1/4. The chance of observing a one is D = (1 + 3h)/4. Given a one, the two conditional obstruction probabilities are h/D and 1/(4D). Given zero, both vanish.

Mix A and B with weights 3/7 and 4/7. The two laws assign the same probability to every observed history, so these weights survive conditioning. The mixture conditional mean on a positive observation is (3h + 1)/(7D) = 4/7, exactly the current rule. For any predictor f of this history, its weighted mean Brier loss exceeds or equals the current rule's by the expected square of their difference. Worst-case loss bounds that weighted mean from above. Current attains 3/28 in both laws and is therefore minimax for this pair. Any change with positive probability makes at least one law strictly worse.

This argument covers stationary Brier loss only. It relies on the two particular laws and the symmetry of a one-bit observation. Real images can carry distinguishing cues. An independently established cause or a richer observation could break the symmetry. No conclusion about a real camera, lane accuracy or driving follows.

## Reproduction

Run `python3 -IB test_cause.py` with Python 3.10 or newer. It prints the exact scores including persistence, reversal, all four recovery times and all event masses. [Path enumeration](cause.py) and an [integer forward filter](test_cause.py) agree on 144 scores and three masses. The first independent denominator check failed because it used 3/4 for staying clear in A. The frozen onset probability 1/12 implies 11/12. Correcting this check left the generator and scoring rules unchanged.

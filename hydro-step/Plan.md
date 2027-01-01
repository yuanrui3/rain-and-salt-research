# H3 · Can a learned update keep ordered storm decisions through saturation?

Prospective methods pilot following the [whole-day failure](../hydrology/Results.md). No fitted H3 results yet. The ordinary H1 screen passed, but using afternoon forcing at noon disqualifies the whole-day operator as a physical state estimator. Here we test a causal alternative restricted to the [warm hourly equations](../hydro-cap/Plan.md). This is a manufactured stress test. It neither modifies the outing evaluation nor estimates the value of a real excursion.

## Question

Does a shared, smooth neural correction to a simple water transfer law improve a synthetic choice over persistence and over a model that ignores the storage cap? Does it match the fixed analytical update? Compare to a separate positive-part basis that encodes the known saturation threshold. Prior expectation is that conservation alone will be insufficient. A structured fit can recover a known kink by construction. Do not call that discovery or evidence of a runtime advantage.

## Models and inputs

Run eight ordered one-hour steps, each starting with excess X and groundwater G in mm. C = 59.4 mm. Use raw hourly depth P, v = min(P,10), and d = X+v−C. Predict rejection J of the potentially admissible v. Transfer v−J into soil. Add P−v+J to runoff. Recharge a fraction 1−exp(−1/48) of pre-recharge excess to groundwater, then release 1−exp(−1/840) of the updated groundwater. Use binary64 throughout. No losses, freezing, pond feedback or changed land area. Recurrent application gives an operator on a sequence. No attention to unreceived steps and no full-day branch.

* Held state keeps X and G and predicts zero cumulative transfers. With this fixed readout current-only and persistence coincide. Count once.
* Uncapped ignores storage rejection, J = 0. This deliberately weak analytical control still applies the intake limit.
* Smooth uses a fixed tanh layer and trained linear output. Let z = d/10. Features are 1, z and tanh(2(z−j)) for j in (−5,−4,−3,−2,−1,−0.5,0,0.5,1).
* Hinge uses only max(0,d). Fit a scalar output weight. This control is given the exact shape.
* Analytical uses J = max(0,d) on valid physical states. It represents the exact warm, fixed-area discrete law and is distinct from an independent arithmetic reference.

For both fitted arms minimize squared local storage-equation residual J−max(0,d), solving NumPy least squares with rcond 1e−12 and no intercept beyond the specified features. Fit once using all pairs of X in (0,6,12,18,24,30,36,42,48,52,55,58) and P in (0,1,3,6,9,10,14), in this order. G need not enter the fit as the storage law is independent of it. This is regression on a known constitutive law, mathematically equivalent to supplying a one-step physical target. It is not an unsupervised discovery of hydrology or a nonlinear end-to-end neural operator. At inference clip both predictions of J to [0,v] only. Do not silently enforce storage capacity or reset excessive stock. Report clipping and maximum pre-recharge capacity excess. Preserve any failure. No tuning or refitting.

## Cases and controls

Use X in (4,25,44,50.4,57), each with G in (32,81). These starting states do not appear in the fit. Cross all ten starts with four pairs of eight-hour depths (mm), each sequence and its reversal.

| Family | Forward hourly depths |
|---|---|
| Light | 0, 0.5, 0, 1.5, 0, 0, 0, 0 |
| Capacity | 8, 4, 2, 0, 0, 0, 0, 0 |
| Bypass | 15, 0, 0, 0, 0, 0, 2, 0 |
| Second burst | 4, 7, 0, 0, 0, 1, 4, 3 |

These constitute 80 paths with no trajectory fitting. Reversal pairs, groundwater variants, forecast weights and reports from a path are dependent controls. Report fixed counts and averages, no confidence intervals. The fit grid samples individual states and inputs, so no claim of independent weather/site generalization. Use no game outcomes.

For every state and family, use three conditional issues assigning forward weight 1/4, 1/2 or 3/4 and the balance to reverse. The same weights define the conditional truth to isolate transition error. A visit at hour eight succeeds when terminal excess is at least 50 mm and total land runoff at most 5 mm. The sole route returns by minute 540, sunset 600. Success earns +1, failure −1, home zero. Choose a trip only for probability strictly above 1/2. Check a separate ineligible tie at sunset. Do not train on these rules, IDs, probabilities or outcomes. Give each of 120 issues equal weight. Report the number with distinct forward and reverse success labels, reference ties and trips, wrong choices, conditional expected regret and excess expected Brier score. Also show disagreement by storm family. No claim about fungal biology.

## Checks and decision

Use an independently implemented high-precision decimal transfer ledger as reference, crediting infiltration before recharge. Compare all four coordinates at every hour. Require analytical agreement within 1e−9 mm, no invalid reference hours, positive examples of both rate and capacity rejection and identical analytical decisions. Check that no terminal reference threshold is within 1e−9 mm before attributing decision disagreement to learned dynamics. Retain results as inconclusive on a numerical ambiguity. Check for every method identical first four output records under changes only to the suffix, and after independently resuming from the fourth record. Test a separate deliberately future-dependent negative control. Require a repeated physical input to yield the same readout regardless of forecast weight. Never pass probabilities into a model. Assert finite values.

Report hourly mean absolute errors in X, G, cumulative runoff and cumulative release, worst absolute cumulative mass defect relative to actual input, number of invalid hours, peak pre-recharge capacity excess and number of clipped predictions. Invalid means a negative coordinate or incremental transfer, admitted water greater than v, a pre-recharge capacity excess or post-recharge X above exp(−1/48) C, all with tolerance 1e−9 mm. Count clipping above that tolerance. Screen smooth against both weak controls for strictly smaller regret and lower soil and runoff errors, plus zero invalid hours, mass defect ≤1e−9 mm and all causality checks. Require a positive count of issues with different member labels and a nonconstant reference choice. Report any gap to analytical separately. Even a pass does not justify replacing the analytical solver. No learned material, real rain, substrate behavior or scheduling claim.

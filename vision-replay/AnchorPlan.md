# O1ad · Does an earlier-looking feature depend on later observations?

January 1, 2027. Frozen before implementation or numerical checks. The [source review](WorldModel.md) motivates a small offline design audit. It makes no claim that a released model reads a particular feature. No model weights, video, simulation of a vehicle, recordings, policy outputs or real data.

## Question

Does a rule that checks only direct observed inputs certify that a prediction uses no later evidence? Require a counterexample retaining the forecast time and the same nine observed history times. Report the responsible observation names, whether the failure is capture time or availability, and how much later the latest required evidence arrived. Use integers in milliseconds. Equality at the cutoff passes. The rule tests documented access to recorded inputs. It cannot certify execution time, absence of unrecorded inputs, functional dependence or independence of a fitted model.

## Fixed cases

Use cutoff 2000. Invent nine paired history observations at 400, 600, …, 2000 and five later anchors at 2200 through 3000 in steps of 200. By default make availability equal to capture. These are illustrative times, not an inferred frame rate. Represent each history feature by its observed history and any permitted upstream dependencies. Include a fixed, predeclared seed. Do not use a target response. Declare all node identities, kinds and parent edges. Check the following cases.

1. A cold prefix with no recorded future ancestor. Unused later observations may exist elsewhere in the inventory.
2. A conditional reconstruction allowing both the target and each cached history feature to read all five anchors. This is a positive control for later inputs, not a defective reconstruction.
3. Remove direct anchor edges into the target only. Leave the caches unchanged.
4. Rebuild the cache but append a frame generated earlier under future conditioning. Give that generated node no fictitious recorded time. Keep its true input ancestry.
5. Rebuild all conditioned representations from the prefix and a fixed seed. A clean replacement should agree with case 1 on the evidence cutoff.
6. Use the cold prefix but delay just the final observation’s availability by 1 ms. Then test a 1 ms delay on a lone camera endpoint of a paired input. Repeat with only recorded motion from after the decision passed through a feature.

Independently enumerate expected sets of reachable recorded observations by hand. Compare direct observations with the complete ancestor set, and check the latter with a second traversal operating in a different direction. Report each scenario separately. Repeat with renamed nodes and reversed declarations. Reject duplicate identities, ambiguous kinds, cycles, missing parents, invalid times and empty recorded ancestry for the target. Verify unreachable future changes do not affect the report. Do not confuse a blind direct check with a verified clean prefix.

## Interpretation

If the transitive test misses even one specified late input or flags an unused future as required, withhold a correctness claim. If a counterexample succeeds, it applies to this declared dependency graph. A real model might not use information that the graph permits. Assessing actual reliance would require a separate intervention with controlled stochastic variation. The result cannot establish camera fidelity, lane accuracy or driving performance.

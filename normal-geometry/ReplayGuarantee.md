# Four bytes protected two rankings. Sixteen also reduced both error bounds.

A [single favorable weighting](ReplayRepair.md) leaves open what happens under other choices. We tested all storm multipliers within 13.4% of equal weight on the same 164 synthetic training pairs. Two different single-row patches kept the normal and roughness rankings correct throughout that range. **Both made the worst score discrepancy larger.** Four rows were necessary and sufficient to keep both rankings and reduce each channel's worst discrepancy relative to the unpatched replay.

The base stores 13-bit frost, predicted coverage, binary32 network parameters and site features in 7,616 bytes. Each patch adds one row index byte and three bytes refining eight frost inputs. The schema and patch count are assumed known. The comparison uses continuous frost with the same binary32 arrays, coverage and binary64 arithmetic. We selected patches offline using this target. Nothing here establishes which rows to choose for new weather.

## What the bounds measure

For each channel let dᵢ be the both arm's squared schedule drift of the history contrast minus main's, summed over sites for pair i. The sign of the weighted sum gives the ordering of RMS drift. Divide target and replay contributions by the same positive constant, the sum of that channel's unweighted target contributions. Let y denote the normalized replay vector and e its difference from the normalized target.

For independent storm multipliers between 1−r and 1+r, the smallest signed sum and largest absolute discrepancy are

    margin = sum(y) − r sum(|y|)
    error  = |sum(e)| + r sum(|e|).

These follow by moving each weight to the endpoint that favors the chosen sign. The two channels can attain their extremes at different corners. Margins above zero in both protect both rankings for every shared weighting. Error here measures the discrepancy in a weighted sum of squared scores before renormalizing the weights. It gives no bound on perceived appearance.

## How often can one row protect both rankings?

| Radius | Base passes | Passing singletons | Passing pairs | Passing triples |
|---|---|---:|---:|---:|
| 10% | Yes | 163 | 13,201 | 708,349 |
| 12% | No | 34 | 4,376 | 287,951 |
| 12.5% | No | 8 | 1,206 | 91,742 |
| 13% | No | 3 | 519 | 42,797 |
| 13.4% | No | 2 | 318 | 25,347 |

At 14% the continuous target itself lost its positive roughness guarantee. We excluded that radius from preservation claims. At eligible radii integer sign checks agreed with floating-point decisions for every subset through size three. We checked the channel-specific extrema by replaying the first successful minimum-size patch set at each radius. See the [plan](ReplayGuaranteePlan.md), [enumeration](replay_guarantee.py) and [counts and unscaled margins](replay-guarantee.txt).

## Protecting the magnitude as well

At 13.4%, 50 singletons reduced the larger channel error without protecting both signs. Choosing the greatest reduction in absolute frost input error left both margins negative.

| Layout | Bytes | Normal error | Roughness error | Normal margin | Roughness margin |
|---|---:|---:|---:|---:|---:|
| Base | 7,616 | .32760 | .26348 | −.10501 | −.10657 |
| Best singleton by maximum error | 7,620 | .28572 | .27523 | −.07302 | −.09117 |
| Protected singleton A | 7,620 | .19383 | .36134 | .02876 | .02159 |
| Other protected singleton | 7,620 | .20453 | .37514 | .01922 | .03646 |
| First qualifying four-row layout | 7,632 | .21850 | .25449 | .00939 | .00663 |

The last row must improve each error relative to the base. It need not maximize either margin. No subset of at most three rows satisfied all requirements. We checked every such subset independently in floating point and integer arithmetic on the supplied endpoint values. A second search expressed the two margins and both directions of each error bound as six strict inequalities. A partial selection was discarded only when even its best remaining contributions for some inequality could not suffice. This search reproduced the failures and found a four-row witness. Decoding its mixed inputs reproduced the predicted field bytes and its corner scores agreed with the integer check. We stopped at the first witness of minimum size.

* [Magnitude plan](ReplayFidelityPlan.md), [singletons](replay_fidelity.py) and [scores](replay-fidelity.txt).
* [Joint requirements](ReplayJointRepairPlan.md), [exhaustive test](replay_joint_repair.py) and [negative results](replay-joint-repair.txt).
* [Search extension](ReplaySearchPlan.md), [pruning and controls](replay_search.py) and [witness metrics](replay-search.txt).

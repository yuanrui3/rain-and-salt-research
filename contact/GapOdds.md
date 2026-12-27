# Keeping the probability of a shared reading path across joins

The [decision mask](GapLikelihood.md) can discard probability. Even retaining the total probability under both worlds for each pair of endpoints can lose information. For the two analytic action examples, pooling by endpoints before computing the classification error overstated it under both tested priors.

## What to retain

Keep each segment's first and last error pairs. For each path let k be the number of transitions leaving zero in the first world minus that count in the second. The probability of the path under the second world divided by its probability under the first is (3/2)ᵏ. This follows because the transition probabilities are 1/3 from zero and 1/2 from either extreme. Both initial distributions are uniform.

Group paths by endpoints and k. For each group store the summed first-world transition probability, multiplied by six per transition to give an integer. A transition contributes two from zero or three from an extreme. At a shared observation match the error pairs, add exponents and multiply the scaled masses, summing contributions to identical groups. The two segments share a reading and no transition. A singleton has exponent zero and transition mass one per admissible error pair. This calculation retains all paths, including those omitted by resets.

For a length-n trajectory, divide each scaled mass by 3 × 6^(n−1) to include the initial probability once. Call the result p and set q = p × (3/2)ᵏ. For a prior π on the first world, sum min(πp, (1−π)q). Because the ratio is fixed within a group, this agrees with summing transcript by transcript. Pooling different ratios first can only increase the result. Strict increase requires terms favoring opposite decisions in a pooled group.

## Checks

| Material and phase | Shared paths | Occupied groups | Exact error, prior 1/2 | Pooled estimate, prior 1/2 |
|---|---:|---:|---:|---:|
| Neural 251 | 0 | 0 | 0 | 0 |
| Analytic 142 | 96 | 16 | 1115/53747712 | 11825/429981696 |
| Analytic 251 | 256 | 19 | 775/20155392 | 34375/644972544 |

Among 6,561 ordered length-four pairs, 4,585 had shared paths. Pooling overstated error for 1,400 pairs with equal priors and 984 with prior 1/3. All split points agreed with the unsplit computation. Literal enumeration verified both priors. These scores describe a specified error law on synthetic signals. The exponent range and integer bit lengths can grow with the number of readings. A [known final time](GapTail.md) allows additional mergers. See the [plan](GapOddsPlan.md), [calculation](gap_odds.py) and [exact results](gap-odds.txt).

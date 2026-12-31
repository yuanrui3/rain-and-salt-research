# What does the order of the rain buy the planner?

A lower regret than persistence can come entirely from knowing how much rain is forecast. This constructed example asks how well a planner could do if it knew every pair's number of successful outcomes but could not tell which time ordering succeeded. This is a comparison to an oracle with access to the unordered labels. It is a bound on a restricted representation, never a deployable policy.

## One route and two weather paths

Consider a trip returning before sunset, worth +1 on success and −1 otherwise. Staying home earns zero and wins ties. With event bits f and b for a storm and its reverse, q = wf + (1−w)b. Take forward weights w of 1/4, 1/2 and 3/4 equally often. Assume the same probabilities govern the outcomes. Consider any predictor that gives the members identical scores after their time order is discarded, then pools by a weighted mean. It returns the same probability for all three issues. This includes a common score from total depth or a depth histogram at a fixed starting state. It excludes a predictor that sees an ordered ensemble mean, a member ID, or the weight as a separate feature.

For identical true labels, the oracle can predict perfectly. For a mixed pair the three true probabilities are 1/4, 1/2 and 3/4 in some order. The oracle minimizes mean squared error by predicting 1/2. Its excess expected Brier cost is their variance, **1/24**. A shared binary prediction instead costs **7/24**. A fixed home or trip recommendation forgoes 1/2 of utility once in three issues, giving mean regret **1/6**. Randomization independent of the issue cannot improve this. The oracle can attain the probability and action bounds simultaneously by choosing home on mixed pairs and the correct action on constant pairs.

## A signed account of the value of order

Let predicted member probabilities be a and c. Write errors e = f−a and d = b−c. Since the three weights have mean 1/2 and variance 1/24, the mean excess expected Brier cost equals

    (e+d)²/4 + (e−d)²/24.

The first term measures an error in the pair mean. The second measures an error in the contrast. Under binary predictions, the gain in expected utility over the oracle has a simple count. Each entry below is **six times** the mean gain for one block. Positive means the model does better.

| Truth | Prediction | Six times gain |
|---|---|---:|
| Mixed | Correct order | +1 |
| Mixed | Reversed | −1 |
| Mixed | Constant | 0 |
| Two failures | Mixed | −2 |
| Two successes | Mixed | −4 |
| Constant | Opposite constant | −6 |
| Constant | Correct | 0 |

A fixed prediction on a mixed pair has zero gain even if it is always wrong about one member. One invented split on two successful members cancels the benefit of four correctly distinguished mixed pairs. For example, four correctly distinguished mixed blocks and one split on a double success earn the same utility as the oracle. This comparison can penalize hallucinated sensitivity to timing as well as reward useful sensitivity. A zero aggregate can hide both. Beating this bound would show value beyond the restricted summary in this menu. It could still come from one useful time sample rather than a learned physical law.

## A better probability score can accompany a worse recommendation

Suppose only the forward member succeeds. A predictor that interchanges the two outcomes has excess expected Brier cost 1/6. Its pair mean is correct but its contrast has the wrong sign. A predictor reporting failure on both has cost 7/24. Yet the first incurs regret 1/3 while the second incurs only 1/6. Interchanging the labels sends the traveler on the worse trip at weight 1/4 and keeps them home at 3/4. Predicting failure misses only the latter opportunity. Both stay home at the tie.

More generally let W have any distribution symmetric around 1/2, with m = E|2W−1| and s = E(2W−1)². The interchanged prediction incurs regret m and excess expected Brier cost s. The all-failure prediction incurs regret m/2 by symmetry and cost E(W²) = (1+s)/4. For m positive the regret doubles. The probability cost improves strictly when s < 1/3. Uniform continuous weights give equal probability costs of 1/3 but regrets of 1/2 and 1/4.

## Reproduction and scope

These are exact conditional expectations for a constructed binary event with known probabilities, a single feasible trip and symmetric payoffs. There are no observed events, fitted predictors or biological claims here. With multiple trips or informative features remaining after compression the same bounds need not apply.

Run `python3 -B decision-cover/blind_order.py` from the repository root. The [calculation](blind_order.py) checks all 16 binary combinations against explicit outcome costs, the probability decomposition on an exact fractional grid, and the effect of common truth on paired gains. For example, if reverse always fails and forward is unresolved, a policy of staying home has zero gain whether forward succeeds or fails. Both regrets change together. Subtracting their independently bounded ranges can invent both signs.

# Can the saved frost code ignore solver resolution and still remember weather order?

In the [earlier threshold exercise](Separation.md), one set of 28 cuts separated the two weather orders within every training night at each of two integration steps. The **same weather history could still change codes** when replayed at the other step. We now ask whether one five-bit code can satisfy both requirements at once. This retrospective test uses the same inspected synthetic nights. Publish the rules before scoring. Do not refit a forecast, inspect evaluation groups or adjust the thresholds on new nights.

## What must agree

Read the first 512 pairs in each of the two files in the [action study](Plan.md). Verify the same identities, event order and forcing across both exports. Take arrival frost from the first value of the first output triple in each file. Treat the exported binary64 values as exact. Each night contributes four readings, two orders each at steps of 2 and 10 seconds. Keep all 512 nights.

A single nondecreasing code of the scalar reading applies across the entire collection. For each cut t the code increments at x ≥ t. **Stability** requires the two replays of each order to receive the same code, for all 1,024 histories. **Separation** requires opposite orders on the same night to have distinct codes. Different nights may reuse codes. No other information enters the encoder.

The primary decision is whether 31 or fewer cuts can achieve stability and separate every night. Either a single forced collision or a need for 32 or more cuts defeats this claim. Count nights with an unavoidable collision at any precision. Among the remaining nights, report the minimum cuts needed to separate all of them simultaneously, levels and fixed bits. If none remain, use zero cuts, one level and zero bits. This is a finite feasibility calculation with a free shared threshold table. It gives no file-size or forecasting result.

## Construction and certificate

For a single history let [a,b] span its two readings. Stability forbids cuts in (a,b]. Monotonicity forces the entire closed interval to share a code. Merge the 1,024 closed intervals, including intervals that touch. Different components can always be distinguished by placing a cut at the start of the later component. Report component count and largest number of histories in a component, counting repeated histories separately.

A night collides at all precisions exactly when its two histories belong to the same component. Count direct overlaps between that night's two closed intervals separately from collisions requiring a chain through other nights. For each remaining night the two component ranks i < j define the admissible cut indices (i,j]. Use increasing right endpoints to place cuts. Each time a new cut is required, keep the interval forcing it. These witnesses are disjoint and certify minimality. Check all codes directly on all four observations. Include a [toy example](StableExample.md) where neither night has an internal overlap but another history bridges the first night's gap.

Verify independently by enumerating the sorted distinct observed values as possible cut positions. Between successive observed values the right endpoint has exactly the required comparison outcomes. Discard positions that split any history. Form the admissible choices for each night from the surviving list and compute a longest disjoint sequence by dynamic programming. Verify the same excluded identities, the same optimum and the same component sizes. Test short constructed logs against exhaustive cut subsets, including zero, one and tied observations.

## Controls and relevance to the action

* Reproduce [the earlier result](separation.txt) for a shared set of cuts without requiring stability. For its deterministic greedy cuts, count changed histories and nights with any change. This instability count belongs to that witness only.
* Include uniform five-bit and eight-bit floors, saturating at the largest code. Count changed histories, nights with changes, and within-step collisions separately at both steps. Never treat an unstable witness as satisfying both conditions.
* For the forced collisions, apply the [existing response bound](README.md) separately at each step. The response is the frost after idling with automatic defrost minus the parked frost after 180 seconds. Sum half the absolute difference between the two responses for each forced night and divide by **512**, with zero contribution from all other nights. Include subtotals from direct overlap and chains. This lower bound applies to average absolute response error with equal weights over nights and orders and no access to order or hidden state. The predictor may know the step. Use exact fractions of the exported binary64 endpoints and report twelve decimal places. Check with independent integer scaling. Do not infer that a separated pair can be predicted accurately.
* A genuine weather-order bit always separates both histories stably. It requires information outside this scalar encoder. A constant code is stable and merges all orders. Neither control changes the optimization.

If the decision fails, distinguish inability to meet the two requirements at any bit width from a five-bit capacity limit. A different encoder family, separate tables per history, or tolerance for occasional code changes could give different answers. The two time steps do not span continuous numerical uncertainty.

## What reaches the material?

Repeat the forced-collision bound on the same [analytic frost material](../interaction/Plan.md), without fitting a material or changing the input rule. Use all 64 surface coordinates at the original phase of each night for every order and action. At each site apply the same half-gap bound to the roughness response and to the vector difference of shading normals in the original tangent frame. Take the absolute value or Euclidean norm **after** subtracting the two responses. Average sites within each night. Report direct, chain and combined contributions, each divided by the full 512 nights, for each step to ten decimal places. No angle conversion.

Recompute all 64 sites with the separate scalar trigonometric formula and check the two per-night means to absolute tolerance 10⁻¹². Reproduce the original zero-bit and eight-bit all-night material bounds from [the existing table](results.txt) to its rounding precision. Check that exchanging the orders or actions leaves each bound unchanged. If any check fails withhold the material result. No score measures visibility, and no claim is made about the trained neural material's accuracy.

From the repository root use the following after the protocol is public.

```sh
python -B memory/test_stable.py
python -B memory/test_stable_score.py
python -B memory/test_stable_material.py
python -B memory/stable_score.py
python -B memory/stable_material.py
```

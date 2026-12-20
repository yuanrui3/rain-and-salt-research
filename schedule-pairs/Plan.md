# Does a comparison survive when the two histories update at different times?

A game can update two sites equally often without updating them at the same instant. In the [pond experiment](../penalties/Plan.md) both weather histories always received the same early or late checkpoint when their effects were compared. A shared scheduling error can cancel in that subtraction. What happens if the checkpoint in one history no longer determines the checkpoint in the other?

**Retrospective design.** The original endpoints, common-schedule errors and four-way components were already analysed. Publish this design and synthetic checks before calculating the new crossed scores or selecting any examples. This audit changes which existing predictions are paired at scoring time only. It leaves the original decision and reserved data alone.

## One change with identical endpoint frequencies

Reproduce the [164-pair experiment](../penalties/README.md) with unaltered folds, inputs, checkpoints, reference starts, branch masks, endpoint fits, byte conversion and 16 material sites. Reuse all six learned arms, coarse solver, 60-second replay and continuous solution. Do not train on crossed scores. Do not interpret the exercise as a forecast of how a scheduler actually behaves.

For a single storm, name the wet-first prediction W and the dry-first prediction D. Every effect is W minus D. At either checkpoint, compare that effect to the same ten-second reference contrast. Keep the same pair of checkpoint choices for all sites, channels and competing models.

* **Matched.** Average the errors of early W with early D and late W with late D.
* **Opposite.** Average the errors of early W with late D and late W with early D.
* **Independent.** Average the four errors with equal weight.

Each branch uses each checkpoint half the time in every comparison. Thus its marginal endpoint loss is unchanged, as is the average signed prediction before taking norms. Only the pairing varies. The independent score is halfway between the other two because the averaging follows the loss. This distinction is related to comparing simulations with [common random numbers](https://doi.org/10.1287/mnsc.38.6.884). We use a finite set of deterministic outputs. No variance-reduction guarantee is assumed.

### A check with known answers

Take a storm with a common reference thickness of 2 mm in both histories. One model predicts 3 mm for both early endpoints and 1 mm for both late endpoints. The other predicts 2.5 mm for wet-first and 2 mm for dry-first at either checkpoint. The first model's mean absolute response error is zero under matched timing, 2 mm under opposite timing and 1 mm under independent timing. The second model always incurs 0.5 mm. The comparison reverses even though the signed mean response and mean endpoint error of each model are unchanged.

## Outcomes

The primary comparison is the original higher interaction weight (`both`) minus the lower weight (`main`) in **mean absolute thickness response error**, in millimetres. A negative difference favours the higher weight. Does the preference on matched schedules remain strict under independent scheduling? Repeat against the two-second reference, holding the starts fixed. Report roughness absolute error and Euclidean normal-vector error against the original analytic target separately. Include all sites and pairs. Average the length of each signed vector error, never the lengths of the two branches separately. Show every arm under all three pairing rules for all four measures.

As secondary comparisons, include `both` minus `scaled` and `both` minus `coarse`. For each comparison and measure, give the earliest number of storms whose schedule pairing would need to change to lose the matched preference, and the earliest number that could strictly reverse it. These are sensitivity bounds. Selecting storms after observing their errors is not a deployable policy. Use a symmetric tie band of 10⁻¹⁰ in each metric's units throughout. A matched tie has no initial preference. Report an unreachable crossing explicitly.

For storm i let Aᵢ and Bᵢ be the signed differences between methods under matched and opposite pairing. Switching that storm from matched to opposite adds Bᵢ − Aᵢ to the sum. To attain the lowest total after switching **at most** k storms, add up to k of the most negative changes. Use the most positive changes for the maximum. A swap of a selected change with a more extreme unused one proves the bound. Report original zero-based storm indices for the first loss of strictness and first reversal, breaking equal changes by increasing index. Verify the witnesses by reconstructing the actual paired scores. Different outcomes may have different witnesses.

Use the original index after eligibility filtering. Compute per-storm errors in double precision, convert the stored per-storm matched and opposite mean errors to exact binary fractions, then subtract methods. Compare means with the tie band before rounding. Agreement with the [original averages](../penalties/weather.txt) means an absolute difference at most 5.01 × 10⁻¹² for the four order-error columns printed to eleven decimals. Match the original mask and analytic target on each branch even when the checkpoints differ.

## Independent checks

1. Reproduce all original matched response errors to rounding precision. Use the original physical reference and analytic material. Require the original fit and independent replay checks. Verify the branch frequencies, mean signed prediction invariance and the independent score by explicit four-cell enumeration.
2. At each site, write the prediction errors relative to each branch's own reference in order wet early, dry early, wet late, dry late. Define H, S and I as the corresponding signed sums with weights (+,−,+,−), (−,−,+,+) and (−,+,+,−), each divided by four. The matched signed errors are 2(H±I) and the opposite ones are 2(H±S). Verify these vector equalities and confirm that mean squared response errors are 4(‖H‖²+‖I‖²) and 4(‖H‖²+‖S‖²) respectively. This is an arithmetic check only. The primary scores use unsquared distances.
3. Independently check the switching bounds by a recursion that retains the minimum and maximum totals for every exact count, then takes the running extrema. Require agreement within 10⁻¹² on mean scores and identical decisions at all budgets. Require agreement of all three pairing rules within 10⁻¹² for the aligned 60-second and continuous controls. Stop and report any discrepancy. Retain all failures and ties.

[Invented examples](test_budget.py) check the [selection calculation](budget.py) by exhaustive enumeration. Run `python -B schedule-pairs/test_budget.py` from the repository root. No new trials of weather order, learned weights, game frames or human perception are implied.

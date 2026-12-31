# One starting soil state can settle a decision

Forecast members describe different possible futures from the same present. If the present soil is uncertain, evaluating a separate worst case for each future can imply an impossible starting state. In the following constructed example, **the common starting state settles two decisions that independent bounds leave open**. In a third case the action changes at just one point.

## One stop

Use the [specified comparison](SharedPlan.md). Write D for the initial deficit relative to capacity in mm. For hourly input P ≤ 10 mm, the pre-recharge soil excess is C−max(D−P,0), and runoff is max(P−D,0). The criterion of terminal excess at least r(C−w) and runoff at most w is therefore exactly

    P−w ≤ D ≤ P+w.

Here w is an illustrative common allowance, with w = 1 mm unless indicated. The uncertain starting deficit is in [7,9] mm. No probability distribution over D is assumed. Members are equally likely conditional on each D. Success pays +1, failure −1, and staying home pays zero and wins ties.

| Inputs in mm | Separate initial deficits per member, min to max | Shared initial deficit, min to max | Best action with shared state |
|---|---|---|---|
| 7, 8, 9 | 1/3 to 1 | 2/3 to 1 | Visit throughout |
| 6, 10 | 0 to 1 | 0 to 1/2 | Home throughout |
| 7, 9 | 0 to 1 | 1/2 to 1 | Visit only at 8 mm |

The ranges give **extrema**, with no assertion that every intermediate probability is achievable. In the first row the central member passes everywhere. The other two each pass on one closed half of the interval, so at least one must pass. In the second row the two members qualify only at opposite ends. In the third row exactly one qualifies except at their shared endpoint, where both do. Checking only the open regions would incorrectly declare home optimal throughout the third row. The conclusion at a single point depends on the stated inclusions.

## Two outings

Return to the first row. Route A uses w = 1 and route B uses w = 1/2. Route B's three intervals touch at 7.5 and 8.5 mm. At either point A and B tie at 2/3. Elsewhere A strictly dominates B. With priority for A there is a common optimal recommendation. With priority for B the selected key changes at two isolated points, even though the optimal payoff never changes **between priority rules**. This distinguishes preserving a particular action from preserving its value. These examples use exact endpoint comparisons. A rounded measurement generally cannot identify equality without additional information.

## Computation

With M forecast members and one eligible destination, clip each success interval to the admissible domain. Discard empty intervals and retain singletons. Sort the endpoints, including both domain boundaries. At each event, add all starting weights, record the value at the point, subtract all ending weights, then record the value on the next open cell if any. The score is constant between events. This gives exact extrema in O(M log M) time and O(M) storage for exact comparisons. The [arithmetic control](check_shared.py) also evaluates the original storage inequalities independently.

This method uses a single scalar uncertainty, fixed weights and known interval conditions. It can be applied to the [monotone terminal soil and runoff rule](Choice.md) when those conditions hold over a longer horizon. Many resulting intervals would require a separate inversion and numerical error analysis. No such claim is made for actual mushroom visibility, a changing ground surface, multiple uncertain sites or a state-dependent distribution of future weather. The result concerns an analytical planning diagnostic. No learned policy or sample of trips was evaluated.

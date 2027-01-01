# When staying home limits the cost of being wrong

The same forecast can recommend a trip at issue and favor staying home under a sufficiently cautious rule. Here the rule minimizes the largest score lost to a challenger who knows the shared correction and member weights. It has no penalty for going out. [This calculation](PulseRegretPlan.md) uses one synthetic example and does not choose a level of caution for a player.

Use the [two sites](PulseUnion.md) and variation radius η from zero to one. Define the regret of each fixed action as the maximum of zero and all challenger advantages over that action, taken over allowed corrections and weights. The challenger must face the same weather as the action being evaluated. Ties favor home, then A, then B. All formulas below follow from the following member scores.

| State | Home | A | B |
| --- | --- | --- | --- |
| Inside | (0,0,0) | (−1,−1,−1) | (1,−1,1) |
| Outside including boundaries | (0,0,0) | (1,1,−1) | (1,−1,1) |

* Home loses most to A outside. Move mass from failure to success until member 3 empties. B starts with a smaller score and cannot grow faster. Thus H = min(1, 1/2 + 2η).
* A loses most to B inside. A scores −1 there under every distribution, and B can attain min(1, 1/4 + 2η). Thus A's regret is min(2, 5/4 + 2η).
* B loses most to A outside. The transfer from member 3 to member 2 gives four units per mass, then from 1 to 2 gives two. Thus B's regret is min(2, 1/4 + 4η, 3/4 + 2η).
* Filling the gap keeps the outside state only. H and B's regret are unchanged. Against A, B has differences (0,−2,2), starting at −1/4. Move mass from 2 to 3 until 3/8 has moved, then from 1 to 3. Home's advantage is at most min(1, −1/2 + 2η), always weakly smaller. The apparent regret of A becomes max(0, min(2, −1/4 + 4η, 1/2 + 2η)).

The nominal rule always selects B on the true windows. The minimax choice is B below 1/8 and home starting at 1/8. The filled approximation chooses A below 5/16 and home starting at 5/16. Both cutoffs include equality on the home side. In particular, the shortcut can send the player out even when the true minimax rule favors staying home.

| Radius | Issued B loss | Filled choice | Filled prediction | Filled choice true loss | True minimax | True minimax loss |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 1/4 | A | 0 | 5/4 | B | 1/4 |
| 1/16 | 1/2 | A | 0 | 11/8 | B | 1/2 |
| 1/8 | 3/4 | A | 1/4 | 3/2 | Home | 3/4 |
| 3/16 | 1 | A | 1/2 | 13/8 | Home | 7/8 |
| 1/4 | 5/4 | A | 3/4 | 7/4 | Home | 1 |
| 1/2 | 7/4 | Home | 1 | 1 | Home | 1 |
| 1 | 2 | Home | 1 | 1 | Home | 1 |

Every loss is a worst-case score difference in the constructed set. A different maximizing weather instance may be used for each fixed action. These values do not describe average performance, the frequency of forecast errors or what players enjoy. A more cautious rule can forgo a pleasant trip. To study that cost one needs separate outcomes.

The [independent check](test_union_regret.py) enumerates candidate weights on sixteenths. A linear contrast reaches a maximum by moving mass from lowest scores to a highest score. Because starting masses and radii are multiples of 1/16, all such transfers can be made in whole grid steps. Enumerating the two states suffices because the member scores are constant in each.

# Which outings really had the same outcome?

Two planners each took two trips and succeeded once. One decision sent both planners out. In a second decision only A traveled, and in a third only B traveled. Did they perform equally well on the decision where both went out?

Let x and y be their binary outcomes when both traveled. Their solo outcomes u and v must be 1−x and 1−y. The difference in success counts on the first decision is y−x. With +1 for success and −1 for failure, the difference in utility there is twice this number. Total utility across all three decisions is zero for each planner.

Suppose we know that A's first trip and B's solo trip have the same outcome. Suppose also that B's first trip and A's solo trip have the same outcome. These links require independent justification. A destination name alone cannot establish them. Different weather, times or views can change the result.

| First outcomes x,y | Solo outcomes u,v | Difference y−x | Violated equalities |
|---|---|---:|---|
| 0,0 | 1,1 | 0 | Both |
| 0,1 | 1,0 | +1 | Neither |
| 1,0 | 0,1 | −1 | Neither |
| 1,1 | 0,0 | 0 | Both |

Either equality excludes a tie because each reduces to x+y=1 after imposing the totals. Removing either one separately leaves the answer unchanged. Removing both admits a tie. The attainable differences can have a gap, so reporting only the extremes would hide this dependence.

## Counting assumptions

For a specified pair of success totals and desired difference, minimize the number of violated equalities over all compatible bit assignments. This gives the fewest links one must release to admit the claimed difference. Each assignment requires releasing every link it violates, and removing just those links suffices. When several links depend on one assumption, we can instead count each affected group once. Specify the groups before inspecting outcomes.

The [check](test_link_cost.py) considers each of six pairs of occurrences absent, in group one or in group two. For every such design we test nine pairs of totals and three differences. One calculation fixes x and derives the other bits. The second removes subsets of links or groups, merges connected occurrences and accumulates attainable totals over those components. The two calculations agreed on all 19,683 combinations.

* 8,748 were impossible even with all equalities removed.
* 1,719 were possible without breaking any.
* 9,216 needed at least one break. In 5,724 of these the group count was smaller.

The largest saving was three. Place all four links between first and solo trips in one group. With one success each and a tie on the first decision, every link breaks together. The number also depends on how the same constraint is written. For outcomes 0,1,0,1 in x,y,u,v order, a chain joining consecutive entries costs three breaks, while all pairwise equalities cost four. Both originally require all entries equal.

These are counts of constructed cases. They estimate neither the frequency of mismatches nor a policy advantage. This diagnostic cannot repair missing evidence that two observations came from the same branch.

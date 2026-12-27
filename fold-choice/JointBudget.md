# Six scores, one set of predictions

A blend can improve the wet-first prediction and the dry-first prediction separately yet make their difference less accurate. Can we improve all three at once, for both roughness and normals?

**Three of 128 fitted models admit such a construction** under a deliberately permissive rule. A separate weight can be chosen for each storm, site, weather order and material channel, using the reference. Each blended prediction must serve both its own endpoint score and the wet-first minus dry-first contrast. All four endpoint scores and both contrast scores must beat the unblended coarse solver by more than 10⁻⁹. These are mean scores across the same 164 synthetic pairs and 16 registered sites. We require no improvement at every site. With [one time weight per storm](StormChoice.md), a [subsequent bound](StormResolution.md) leaves exactly one success.

* The [endpoint bounds](EndpointFloor.md) rule out 123 fits, plus both original controls outside the grid.
* Two more fail on roughness alone. Even with both endpoint error allowances fully spent, their best possible contrast errors are about 0.000344 and 0.000353. The coarse score is 0.000306.
* Three pass the roughness test. The normal choices minimizing each endpoint separately miss the contrast threshold in all five cases. A [second construction](NormalPair.md) supplies simultaneous witnesses for the three remaining fits.

## How the roughness calculation works

At a site, subtract the reference from each scheduled roughness. Blending lets the wet-first and dry-first residuals range over two intervals. Begin at the points a and b nearest zero. Moving either point within its interval increases endpoint error by exactly the distance moved. To reduce |a−b|, move them toward each other. A movement in the opposite direction cannot help. Stop when they meet.

Let A and B be the two remaining total endpoint allowances, after multiplying the mean thresholds by the number of sites across all pairs and subtracting the minimum total errors. Let x and y be the possible movements toward the other point, each capped by the current gap g = |a−b|. The greatest possible reduction in total contrast error is the smallest of four quantities.

    A + B
    A + sum y
    B + sum x
    sum min(g, x+y)

These are the four cuts of a flow network with two budget nodes. Each site receives up to x from the first and y from the second and passes at most g to the sink. For a direct construction set z = min(g,x+y). The parts z−y and z−x can only be supplied by their respective nodes. Fill those first, then let either node use the remaining shared capacity x+y−z. We checked the resulting allocation against all four cuts and exhaustively tested 6,561 integer cases on two sites.

The [plan](JointBudgetPlan.md) separates the impossibility bound from a feasible allocation that reserves an extra 10⁻¹¹ per observation. The [scores](joint-budget.txt) give the original contrast error, lower bound and constructed scores. Run `python -B test_two_budget.py` and `python -B joint_budget.py`. The original controls fail the initial screen. This construction does not repair the [thickness error](Blend.md).

# What if every endpoint could choose its own mixture?

In **123 of 128 fits**, even allowing a separate weight for every storm, order, site and channel failed to beat the coarse solver simultaneously on four mean errors. Those four comparisons are wet-first and dry-first roughness and wet-first and dry-first normal error. The remaining five fits cleared this permissive test. Requiring the same predictions to improve both contrasts as well left [three feasible fits](JointBudget.md). The calculation uses the answer at each site, so it cannot establish that a practical method would achieve those scores.

| Interaction weight | Channel | Wet-first wins | Dry-first wins | Wins after averaging orders |
|---|---|---:|---:|---:|
| Lower | Roughness | 4 | 11 | 6 |
| Lower | Normalized normals | 35 | 48 | 43 |
| Higher | Roughness | 1 | 9 | 2 |
| Higher | Normalized normals | 31 | 42 | 37 |

Each entry counts fits out of 64. None tied within 10⁻⁹. Four lower-weight fits and one higher-weight fit improved all four scores. Using unnormalized normals gave the same counts. In both original controls outside the grid, roughness missed the baseline for both orders.

The [selected contrast winner](BlendEndpoint.md) illustrates the limit. Even the best wet-first roughness mixture had mean error 0.000627236 against 0.000548618 for coarse. Dry-first error was at least 0.000639651 against 0.000609074. A common weight cannot outperform the minimum obtained by choosing separately for every site.

## How we computed the minimum

For roughness we clamp the target to the interval between scheduled predictions. For unnormalized normals we project the target onto their chord. Normalizing the blended vector traces the shorter great-circle arc between the two unit normals. In the plane of the arc we measure the direction of the projected target from the midpoint direction and clamp its angle to the available arc. We independently check the endpoints and the stationary point of the normalized chord objective. Equal predictions give a single point. Antipodal inputs are excluded because the normalized blend is undefined at their midpoint.

We average only after minimizing site errors. The [plan](EndpointFloorPlan.md) retains all registered sites including those without coverage. The lower bound concerns blends of these two predictions. An update to the simulated state or a different material can leave this set.

Run `python -B endpoint_floor.py` for the [full scores](endpoint-floor.txt) and `python -B test_endpoint_floor.py` to verify both endpoint reports.

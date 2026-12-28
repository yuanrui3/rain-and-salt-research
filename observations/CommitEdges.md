# Every additional correction increased mean thickness error on this grid

[Plan](CommitEdgesPlan.md) · [All comparisons](commit-edges.txt) · [Code](commit_edges.py) · [Checks](test_commit_edges.py)

We kept the [same eight physical steps](Commit.md). Pick one step and leave the other seven choices fixed. Enabling the learned result at that step increased the mean error in the effect of weather order on thickness in **1,024 of 1,024 comparisons**. This held in each duration group and with either numerical reference. It applies to the original 56 synthetic training pairs and this fitted update.

There are eight possible steps and 128 settings of the other seven. We compare the two paths after all eight updates, including any changes to the inputs of later calls. Each path uses one schedule for both weather orders and every pair. The comparisons overlap.

| Storm pairs | Lower thickness error | Lower roughness error | Lower normal error |
|---|---:|---:|---:|
| 32 at 64 minutes | 0 | 15 | 0 |
| 24 at 128 minutes | 0 | 12 | 12 |
| All 56 | 0 | 2 | 0 |

Each count is out of 1,024, with no ties at 10⁻⁹. Entries count changes that reduce mean absolute error in the wet-first minus dry-first response. The normal score uses vector length. Across all 56 pairs the two roughness improvements came from enabling step three or four, once each.

## When does a local improvement beat the physical control?

Starting from the physical path, reach any other schedule by enabling its selected corrections one at a time. Every such addition raised mean thickness error, so the physical path uniquely minimizes that error over the 256 schedules. This says nothing about a particular storm, and does not compare schedules unless one contains all the corrections of the other.

The two local roughness improvements in the pooled comparison still left every nonempty schedule behind the physical control on roughness. In the longer group alone, five schedules beat the control on roughness and five beat it on normal error. The two counts alone cannot establish that the same five schedules succeeded. No schedule improved thickness and both material measures together. No single step change improved all three measures together either.

[Could the result depend on a single storm?](CommitDeletion.md)

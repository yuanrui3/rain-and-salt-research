# How a comparison can allow a reversal that no camera pose supports

In the five-site example, A has lower mean absolute error by 2/5 under **either** allowed camera pose. Pooling the allowed edges before matching lets B appear better by up to 14/5. The matching that favours B uses one pose for the first two sites and the other for the next two.

[Fixed design and inputs](Shared.md) · [Solver and permutation check](shared.py) · [Every interval and infeasible pose](shared.txt)

## Two ways to lose information

**Giving each forecast its own reference.** In the two-site independent bounds case, the identity assignment gives losses of 0 and 1 for A and B. Swapping the readings raises both losses by 4. The difference is always −1. Combining A's worst loss with B's best gives +3, which cannot occur when the two models share a reference. In the endpoint check, separately bounded losses also admit a positive difference where a shared match allows at most a tie.

**Giving each region its own pose.** In the five-site example the two poses exchange the losses on the first two pairs of sites. Those four sites together give equal total errors. A matches the last reading and B misses by 2. That fixed advantage, divided by five sites, explains both endpoints. In the disconnected control, the same local edges really are independent. There the difference can range from −18/5 to +14/5. Pooling edges is appropriate only under that weaker constraint.

| Case | Shared reference and pose | Separate loss bounds | Pooled edges |
|---|---:|---:|---:|
| Independent bounds | [−1, −1] | [−5, 3] | [−1, −1] |
| Endpoint check | [−1, 0] | [−2, 1] | [−1, 0] |
| Coupled pose | [−2/5, −2/5] | [−2/5, −2/5] | [−18/5, 14/5] |
| Disconnected | [−18/5, 14/5] | [−18/5, 14/5] | [−18/5, 14/5] |
| Incompatible poses | unavailable | unavailable | [−2, 2] |

Entries are extrema of mean absolute error for A minus that for B in arbitrary units. In the last row, neither pose can assign all sites. A positive or negative score from their union would compare forecasts where the specified instrument supports no comparison at all.

## Controls and limits

Of the eleven constructed cases, shared assignments favour A throughout three and B throughout two. Two cases allow a reversal, one is tied throughout, one admits a tie at an endpoint and two are infeasible. All three calculations agree for the anchor, contested sample, no complete match, tied, reversal, disconnected and one viable pose cases. In the last of these the first pose fails and the surviving pose favours B.

Run `python observability/shared.py` from the repository root. The program reads the published fixture table. For each pose it optimizes over subsets of used targets and retains a permutation attaining each endpoint. It also enumerates bijections independently, checks the witnesses and applies the four transformations in the design. Both relaxed intervals contained every feasible paired interval.

These examples demonstrate what the assumptions permit. They do not estimate registration error in a particular device. If site IDs are known, use them. For uncertain data, the allowed assignments must be justified without looking at either forecast's errors. A paired range spanning zero can still contain useful information about the size of any possible reversal.

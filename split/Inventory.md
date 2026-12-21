# What can go wrong if a whole comparison disappears?

A capture log shows 128 records. Each of its 16 comparisons contains both histories, both update schedules and both methods. No storm, surface or path appears on both sides of the split. Is that enough to certify the planned test?

**The same 128 records fit two different accounts.** They exactly match the [two separate crossings](Results.md). They also match what would remain if a seventeenth comparison had been used in training and went missing from the log. That comparison shares a surface or camera path with six test comparisons. The log alone cannot distinguish these cases. This is a constructed example, with no claim about actual data loss.

[Plan](InventoryPlan.md) · [Checker](inventory.py) · [Independent tests](test_inventory.py) · [Computed counts](inventory.txt)

## Before scoring

1. Retain a separate, fixed manifest of planned examples and a record of prior use, including fitting and model selection. Agree on the protected source identities and required variants in advance. A training source remains protected even if the corresponding capture is unavailable.
2. Pass the complete manifest, the arrival log and the required variant names to `reconcile(plan, received, required)`. Use the [same fields](Results.md#applying-the-check) with every membership assigned. A conflict in the plan stops the check before the first arrival is read. Reject changes to protected identities, memberships, variant names and parent links. Reject duplicate and unexpected records.
3. Read `absent` for entire missing examples, `partial` for incomplete ones and `missing` for every missing example and variant key. The number under `complete` counts matched examples. Only `ready` permits the next checks. Preserve missingness and its reason. Never infer dry ground, zero frost or a zero effect from missing evidence.

Identity checks rely on accurate source records. Two renamed copies without a shared parent can still defeat this rule. A complete inventory also says nothing about whether the camera saw the intended site. Check [history and timing](../observability/Quartet.md) and [sampling support](../observability/Sampling.md) separately.

## How many losses could hide every conflict?

Count whole examples in each fixed design. A pair conflicts when one training and one test example share any protected identity. The last column requires that the surviving log still contain at least one example on each side.

| Design | Examples | Conflicting pairs | Fewest losses | Fewest with both sides present |
|---|---:|---:|---:|---:|
| Separate crossings | 16 | 0 | 0 | 0 |
| Additional training example | 17 | 6 | 1 | 1 |
| Uneven parent overlap | 5 | 4 | 2 | 2 |
| Complete parent overlap | 5 | 6 | 2 | Impossible |

The extra training example touches four tests by surface and four by path, with two in common. Losing it hides all six conflicts. In the uneven case, one training example shares a parent with all three tests. The other shares a parent with only the first test. Losing the first training example and the first test hides all four conflicts. When every training example shares a parent with every test, hiding every conflict requires an empty side. The same six conflicts can therefore mean very different things.

Make one vertex per example and draw each conflicting pair as an edge. A loss pattern hides all conflicts exactly when it touches every edge. By [König’s theorem](https://users.eecs.northwestern.edu/~nickle/combOpt/lec1.pdf#page=2), the smallest number of such vertices equals the maximum number of edges with no shared endpoint in this bipartite graph.

To keep both sides populated, consider each nonconflicting pair of survivors, one from each side. All their neighbours must be lost. Count those neighbours once, then add the maximum matching size on the remaining graph. This suffices because the two survivors are now isolated. Every qualifying log contains at least one such pair. Take the minimum over pairs, or report impossibility when there are none. This counts a risk of incomplete records. It provides no permission to drop comparisons or change the original split.

## Reproduction

Run `python -B split/test_inventory.py` and `python -B split/inventory.py`. Direct enumeration of survivor sets checked both minima on all 682 bipartite graphs with one to three examples per side. The inventory tests cover 64 arrival subsets of a six-record fixture, each of the 128 single-record losses and each of the 16 whole-example losses in the separate crossings. They also check the identical surviving logs, input errors, changed provenance and the order of validation.

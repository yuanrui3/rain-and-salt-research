# Two histories must change codes to separate every weather order

**With five bits and a shared table, only 2 of 1,024 histories had to change codes.** The earlier table changed 26. The primary test passed. The new solution used 30 thresholds and had 2 affected nights. Increasing the budget without limit could not reduce the count further.

We required one nondecreasing threshold table to give rain-first and cold-first histories different codes on all 512 synthetic windshield nights at **both** integration steps. For each of the 1,024 histories we then checked whether its code changed when replayed at ten seconds per step instead of two. A change spanning several levels still counts as one changing history.

## Separating the orders

| Cut budget | Cuts used | Changing histories | Nights affected | Total movement | Largest jump |
|---|---:|---:|---:|---:|---:|
| Earlier cuts | 28 | 26 | 26 | 27 | 2 |
| 27 | infeasible | — | — | — | — |
| 28 | 28 | 4 | 4 | 5 | 2 |
| 29 | 29 | 3 | 3 | 4 | 2 |
| 30 | 30 | 2 | 2 | 3 | 2 |
| 31 | 30 | 2 | 2 | 3 | 2 |
| Unrestricted | 30 | 2 | 2 | 3 | 2 |

The budget counts thresholds. At most 31 thresholds give at most 32 labels, which fit in five bits before paying for the shared table. The earlier row uses the [original greedy solution](Separation.md). The other rows minimize changing histories subject to the stated budget, then minimize cuts among tied solutions. The [protocol](ChangesPlan.md) fixes the remaining tie rule.

Repositioning the same 28 cuts reduced the number of changing histories from 26 to four. A 29th cut reduced it to three and a 30th to two. A 31st was unnecessary. Of the two remaining histories, one moved by one label and the other by two.

Total movement adds absolute code differences across histories. The largest jump is the greatest individual difference. Both concern integer labels. They have no physical unit and were not optimized. In a [constructed example](ChangesExample.md), reducing the number of changing histories actually increased total movement.

## Two independent calculations

The [first calculation](changes.py) partitions the sorted readings into consecutive groups. A group can share one code unless it contains opposite orders on the same night at the same resolution. Every history with both readings in one group keeps its code. We maximize this count by comparing possible last groups for each prefix.

The [second calculation](changes_audit.py) works backwards, charging each changing history at the first threshold between its readings. It obtained the same optimum and minimum number of cuts at every budget. We also [replayed the selected thresholds](changes_table.py) by sweeping the readings from low to high, checking every separation and counting every jump. The [full report](changes.txt) gives threshold ranks among the distinct readings, starting at zero.

## What the experiment leaves open

[Holding every code fixed](StableResults.md) forced two collisions. Here we reverse the requirement and allow code changes to keep every order separated. The number of nights with unavoidable collisions in the first problem need not equal the number of changing histories in the second. Both studies reuse the same synthetic training nights. A table chosen using all of them may fail on another night or step size.

Distinct codes do not by themselves predict a response to defrost. If the original order is available at save time, one explicit bit can distinguish it without requiring the frost reading to encode that information. We did not measure a change in forecast accuracy or rendering quality.

```sh
python -B memory/test_changes.py
python -B memory/changes_score.py | cmp - memory/changes.txt
python -B memory/test_changes_table.py
python -B memory/test_changes_report.py
```

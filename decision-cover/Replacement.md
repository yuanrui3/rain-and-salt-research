# When does changing the predictor change the trip?

Suppose two predictors recommend different actions. How much forecast probability must switch from one predictor to the other to reproduce the second recommendation? This diagnostic keeps the two predictors fixed. The [earlier editing problem](ChoiceCost.md) allowed changes to predictions without specifying a second predictor.

Take three weather scenarios and two feasible trips. Each scenario has one positive integer weight. A predictor supplies one success bit per scenario and trip. Choose the trip with larger successful weight if it exceeds half the total, breaking ties in favour of trip one. Otherwise stay home. A switch replaces both bits for a scenario and costs its weight. Divide by total weight for a probability.

## Which switches are possible?

For each trip, group scenarios that present identical inputs. A deterministic prediction must agree within each group. Both original predictors obey this rule. Where they disagree, switching some but not all group members would violate it. Where they agree, any subset leaves that trip's predictions unchanged. These are all the restrictions for this output consistency test. Join members only in groups with disagreement. A switch must include whole connected components of these links across both trips. This does not require the predictor identity itself to be a function of a trip's input.

For weights (1,2,3), suppose trip one always fails. Trip two has distinct inputs and its successes change from 010 to 101. Replace scenarios in order 3, 2, 1. Successful weight goes from 2 to 5 to 3 to 4. The recommendation moves from home to trip two, back home, then to trip two again. A search that assumes monotonicity can miss a switch. As a control, changing 010 to 001 leaves the recommendation at home and costs zero to reproduce that decision.

## Enumeration

[The check](replacement.py) uses all five partitions of three scenarios separately for each trip, and all ordered predictor pairs respecting both partitions. Nested includes equal partitions and either refinement direction (11,920 pairs including partition multiplicities). Crossed uses distinct two-group partitions (1,536 pairs). Only nested partitions are required for successive prefixes of a common input stream. Crossed groups stress different projections. We compare all eight switch masks against an independent enumeration of final tables. Each scenario must match one of its two full vectors. Charge each changed vector once.

Counts after the changed column are restricted to pairs with different recommendations. Under means ignoring links made the minimum too small. Over means joining even unchanged groups made it too large. Both counts their intersection. Cheaper counts forward costs strictly below reverse costs. The opposite inequality has the identical count. Equal compares the two costs. Third counts cases where some consistent mixture selects neither endpoint action.

| Weights | Groups | Changed | Under | Over | Both | Cheaper | Equal | Third |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 1,2,3 | Nested | 7738 | 2578 | 820 | 33 | 1535 | 4668 | 1892 |
| 1,2,3 | Crossed | 994 | 764 | 568 | 368 | 45 | 904 | 8 |
| 3,2,1 | Nested | 7738 | 2578 | 820 | 33 | 1535 | 4668 | 1892 |
| 3,2,1 | Crossed | 994 | 764 | 568 | 368 | 45 | 904 | 8 |
| 2,2,3 | Nested | 7742 | 2519 | 850 | 36 | 1597 | 4548 | 2158 |
| 2,2,3 | Crossed | 1000 | 730 | 592 | 366 | 28 | 944 | 0 |
| 1,3,5 | Nested | 7760 | 2601 | 840 | 37 | 617 | 6526 | 596 |
| 1,3,5 | Crossed | 1002 | 774 | 616 | 406 | 29 | 944 | 8 |

Reversing weight order preserved every summary. The ordered pairs are exhaustive synthetic inputs. Their frequencies say nothing about deployed forecasts, the quality of a trip or the advantage of learning dynamics.

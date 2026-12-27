# Four equal counts came from the same five storms

The [earlier comparison](AccuracyTransfer.md) counted five storm pairs in each of four conditions. **All four sets were identical.** We checked this by matching starting states and ordered weather across conditions. The examples show that the pattern survives these changes to the renderer on those same inputs. They give five examples in total.

A pair qualifies when increasing the training penalty reduces drift and mean contrast error in ice thickness while increasing both measures in both roughness and shading normals. We compared the neural and analytic materials, each with reference and predicted coverage, keeping eight-bit frost and the same analytic target. Both histories were evaluated at the same 16 sites in every condition. The underlying state predictions were shared.

## What equal totals leave open

All four sets lie within the same nine candidates. Two five-member subsets of nine must share at least one member because ten selections cannot all be distinct. They can share as many as five. Across four sets the common intersection can be empty. For instance, take positions 1 through 5, positions 5 through 9, positions 1 through 4 plus 6, then repeat the first set. No position survives all four selections. These example positions are invented.

## Matching the inputs

After recovering the archived totals, the [calculation](membership.py) marked each of the 164 pairs once per condition. In order, the four digits denote neural with reference coverage, neural with predicted coverage, analytic with reference coverage and analytic with predicted coverage. A one indicates all six changes.

| Pattern | Pairs | Pattern | Pairs |
|---|---:|---|---:|
| 0000 | 159 | 1000 | 0 |
| 0001 | 0 | 1001 | 0 |
| 0010 | 0 | 1010 | 0 |
| 0011 | 0 | 1011 | 0 |
| 0100 | 0 | 1100 | 0 |
| 0101 | 0 | 1101 | 0 |
| 0110 | 0 | 1110 | 0 |
| 0111 | 0 | 1111 | 5 |

All six pairwise overlaps were five. The union and four-way intersection also contained five pairs each. Agreement concerns membership under this rule. Individual error values can change.

[Removing frost rounding](EncodingMembership.md) from predictions and targets changed the intersection from five pairs to four. Only two belonged to both sets.

The [independent check](test_membership.py) ignored row numbers, looked up each pair by its two starts and weather arrays, and recomputed all 3,936 directions from the same predictions. The [retrospective design](MembershipPlan.md) fixed the membership test after totals were known. The result does not measure transfer to new storms, phases or viewing conditions.

Run `python3 penalties/test_membership.py` from the repository root.

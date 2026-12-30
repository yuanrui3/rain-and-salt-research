# Counting the smallest forecast change that can reverse a trip decision

A forecast can contain multiple futures that look identical up to the photograph. A deterministic predictor receiving only that prefix must produce the same result for them. Count their weights together before asking whether two such predictors could disagree about the best action. Keep separate any distinct allowed histories or other inputs that can affect a prediction.

Use the [same single safe trip](GateBudget.md). Every member has two common flags, adequate light and clear view. The only variable across planners is the presence of the subject. Assume the two planners agree on both joint tables of subject with light and subject with view. These conditions concern predictions. One binary success log per member cannot verify them.

## A reversal that requires changes in both directions

Weights below are counts out of 31. In each cell, the listed weights are distinct inputs. A one denotes subject presence.

| Light, view | Weights | Planner A | Planner B |
|---|---|---|---|
| 00 | 2, 3 | 1, 0 | 0, 1 |
| 01 | 2, 3 | 0, 1 | 1, 0 |
| 10 | 2, 3 | 0, 1 | 1, 0 |
| 11 | 1, 15 | 0, 1 | 1, 1 |

Only the last cell allows a photograph. Success goes from 15/31 to 16/31. That one-unit net increase requires changing predictions on **16 of 31 units**. In each of the first three cells the only way to change the total by one is to exchange the prediction on weight two with that on weight three. Counting only one-way additions or removals would miss the reversal.

If the last two members differ only after the shutter, they form one input of weight 16. A change of 16 cannot be balanced by a cell of weight five, so no reversal is possible with the same joint tables.

## Exact calculation

Let x and y be success counts before and after a strict reversal, with 2x below total weight and 2y above it. Write d = y−x. Equality of the two joint tables forces net changes in subject counts of d, −d, −d and d in cells 00, 01, 10 and 11. Conversely these changes preserve both tables.

For each of the first three cells, start at net zero with cost zero. At weight w, leave the net unchanged at no additional cost or move by ±w at cost w. Retain the least cost per net. In cell 11 retain a pair of counts, adding (0,0), (w,0), (0,w) or (w,w), charging w only for a disagreement. Combine the four costs for each admissible pair. This covers every deterministic assignment on the distinct inputs because the four cells are disjoint. A model class that ties predictions across inputs may admit fewer assignments.

The [test](test_fixed_prefix.py) compares the complete cost tables to exhaustive pairs of predictions, including reverse order within each cell. It tests all 18,564 multisets of up to six members distinguished by cell and integer weights one through three, including the empty control. Only six multisets permit a strict reversal. This count describes the chosen grid. It is not a frequency estimate for a weather forecast.

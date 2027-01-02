# Three scheduled observations

This invented example supplies the inputs to the [unknown-label check](Unknown.md). Use one component and one ready observation per second. All predictions stay in the table.

| Time | A | B | Full glass label | Label in the sensitivity check |
|---|---:|---:|---:|---|
| 3 s | 1 | 1 | 1 | 1 |
| 4 s | 1 | 0 | 0 | Unknown |
| 5 s | 0 | 1/4 | 0 | 0 |

A label of 1 means obstructed. At 4 seconds the paired loss difference A minus B is +1 if the label is zero and −1 if it is one. The other differences are 0 and −1/16. The [test](test_unknown.py) checks the known-only mean and both possible full means. This sensitivity calculation does not use a known clearance time.

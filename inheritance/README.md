# Where did the weather error enter?

A time skip starts with a saved state. Repairing its calculation can leave the main error untouched if that error entered before the save. The [design](Plan.md) compares repairing the state at the boundary and repairing the update after it. The primary comparison is the final error in the signed wet-first minus dry-first thickness difference. The [results](Results.md) use only the 164 previously inspected synthetic training pairs. They compare the same decoder on all four paths. See [the raw measurements](results.txt) and [table checks](check_tables.py).

In a [comparison of individual events](EventRepair.md), the dry spell was the best single event to refine under the hourly step limit. Under the one-minute limit only the initial preparation reduced error when refined alone.

A [retrospective sensitivity analysis](Omissions.md) bounds the effect of omitting entire pairs using only the saved thickness summaries. A [separate geometric bound](TargetRadius.md) asks how far the shared reference contrast must move to change the material ranking while predictions stay fixed.

## Reading the measurements

The leading numbers after each row type give the fine and coarse limits in seconds. Zero denotes the continuous solution. The pairs and decision rows apply to the whole report. The scalar row gives the number of selected branches and checked returns. Gates count zero, one and two active branches per pair. Boundary rows give mean absolute branch and contrast errors before the skip.

For each output and path, errors list branch MAE early and late, contrast MAE early and late, then RMS contrast drift. Counts give CF better, FC better and tied for each timing. CF fixes the suffix. FC fixes the prefix. Terms give the six signed accounting terms in the order below. Repair lists the prefix and suffix savings, averaging early and late thickness contrast errors equally.

Run `python -B inheritance/study.py` to print the numeric rows. The [archive verifier](verify_summary.py) checks the earlier FC thickness scores. Run `python -B inheritance/report.py` to regenerate the tables from the saved rows. The full repository reproduction checks both outputs.

A [source check](SourceRoute.md) maps all 328 selected histories to the training batch and verifies 2,624 state returns using the scalar solver.

## Invented input checks

From the repository root run `python -B inheritance/test_metrics.py`, `python -B inheritance/test_trace_check.py` and `python -B inheritance/test_replay_paths.py`. The [scalar checks](test_metrics.py) use direct distances and squared sums to verify the [reductions](metrics.py).

The [replay](replay_paths.py) accepts explicit arrays. A [separate check](trace_check.py) compares the recorded states, weather, step lengths, frost bytes and gates against the intended inputs. The tests inject faults and exercise the solver on two invented pairs. They never load the generator. Passing these checks does not validate any storm result.

## Interfaces for reproducing the design

* [Generator](../transition/rollout.py) returns initial state and events with shapes (1024, 2) and (1024, 5, 11) for train. Consecutive rows form a pair. Columns 1, 2 and 8 of each event give fetch, seconds and precipitation, with zero-based indexing.
* [advance](../transition/cell.py) takes a matrix of states, a matrix of events and a maximum step in seconds. Zero requests the continuous solution. State is signed heat and rime. Thickness in mm is max(0, −heat). The [scalar check](../integration/audit.py) takes one state, one event with fetch removed, then fetch.
* [packed](../shelter/check.py) converts states to cover, depth and frost bytes. Unrounded frost is 0.85 times rime times smoothstep(thickness / 1.6). Smoothstep clamps to [0,1] before applying 3x² − 2x³. Pass frost byte divided by 255 and target gate of matching shape to material in neural mode. The last output axis holds normal XYZ then roughness.
* For each output, measure(paths, reference) expects path order FF, CF, FC, CC and schedule order early, late. Axes are path, schedule, pair, history, site, component. The unsplit reference omits the first two axes. Use singleton dimensions for one site or one component. Returned counts are CF better, FC better and tied. The six signed accounting terms are PP, SS, II, 2PS, 2PI and 2SI, using mean inner products.
* Pass only the three hourly comparisons to classify, in reference order ten seconds, two seconds and continuous. Average the two thickness contrast errors per path before classification. The decision compares repairs, with savings in prefix then suffix order.

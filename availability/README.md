# What did the predictor know?

A moisture reading can be a legitimate forecast input at one time and a source of leakage at another. An observation ending at the prediction time may still be unavailable because the instrument reports later. Conversely, an earlier weather forecast can describe a future interval. The [rules](Plan.md) track both times and distinguish the minimum information needed for a prediction from the task that a researcher claims.

## Example

At tick 0, predict the effect of defrost at tick 2. Give the predictor an initial state, an archived forecast and an action plan, all available at tick 0. The [metadata check](evidence.py) follows each dependency of the requested output back to its sources.

| Additional input | Earliest admissible task | Reason |
|---|---|---|
| Coverage computed from the same three inputs | Forecast | The calculation adds no observation. |
| Summary of the realized external weather | Forced replay | Actual conditions became available during the interval. |
| Measured coverage supplied to the renderer at tick 2 | Endpoint rendering | The mask reveals part of the final state. |
| A feature extracted from the scoring image | None | A derived feature inherits the restriction on its target. |
| A state reading at tick 1 | None | This would be an update with an intervening observation. |
| A tick 0 reading delivered at tick 1 | None | The reading missed the issue time. |
| An updated forecast issued at tick 1 | None | It belongs to another forecast origin. |

A final mask used solely to restrict scoring stays outside the predictor graph. The [pond comparison](../penalties/study.py) applies shared reference coverage inside material evaluation. It isolates the effects of state corrections given that coverage. Replacing a mask predicted from the earlier state with the measured one would change the information available to the renderer.

## Verification on invented metadata

Run `python -B availability/test_evidence.py` from the project root. The [tests](test_evidence.py) compare the checker with explicit eligibility sets on a five-tick grid. Of 350 cases, 180 have invalid clocks. Among the valid cases, 31 require only forecast evidence, seven require realized forcing, one requires final state and 131 are inadmissible.

The second test starts with one source of each evidence class. Each of three successive features takes a nonempty subset of the earlier nodes. The last feature is the output. This gives 15 × 31 × 63 = 29,295 graphs. A second traversal expands the source sets directly. The two methods agree on both the contributing names and the task. Adding one missing input to the final feature never weakens its requirements in 86,490 checks. These counts describe the enumerated cases only.

Separate tests reject 24 conflicts across training, development and test partitions, checking history, tray, event family and camera path independently. Four malformed split records and 14 malformed graph or task cases also fail. See [exact output](results.txt).

## Checking the defrost predictor

The [runtime check](boundary.py) used an invented input file in a temporary directory and the original [predictor](../chronology/predict.py). We reconstructed all 100 calls to the fitted model across the original run and four replacements. Each replacement set both action labels to zero for both weather orders of the 128 nights in one excluded fold.

For the fit excluding those nights, all five calls retained identical training features, training labels and query features. Predictions on those nights remained within 10⁻¹⁰ in all six outputs, including the swapped flag control. Each output changed on another fold, where the altered labels entered training. The checker detected both deliberately corrupted inputs. Run `python -B availability/boundary.py` for the [report](boundary.txt).

The reader opens records that also contain scoring labels. The [test](Boundary.md) checks whether the returned predictions depend on those labels. It makes no claim about access permissions. It covers the two-second input adapter only. The invented arrays exercise the interface and have no physical interpretation.

## Use and limits

Use `classify(records, roots, origin, target)` to obtain the least demanding task and the names of all contributing sources. Use `enforce` to reject an insufficient information budget. Record the returned minimum task even if more evidence was allowed. Use `check_transfer` on the entire transfer manifest, with a common history identifier for paired variants. It checks separation of supplied groups. It does not certify that every branch exists or that distinct identifiers describe independent sources.

The validator checks the structure and timestamps of all declared records. Only sources reachable from the requested outputs affect the task. Missing dependencies, false declarations and undisclosed use of outcomes require independent checks at the model boundary. No recorded scene or experiment was classified by executing this metadata test.

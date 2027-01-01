# The next model message can describe a frame already captured

With a 50 ms frame period and a 55 ms model delay, the next published output concerns a frame that ended 5 ms before the current prediction became available. A one-second target using the next 20 frame ends is therefore a forecast of **future reported outputs**. Calling all 20 exposures future physical observations would be wrong. This is a manufactured clock example. The delay was chosen for the test and was not estimated from a recording.

## How to count the overlap

Let a be the current main camera end-of-frame timestamp, d the current model message timestamp, and D = d − a. Under regular period P and N subsequent captures at times a+jP for j from 1 through N, the number ending by d is min(N, floor(D/P)) for D ≥ 0. If the earlier start of the two images is consistently w before the main capture ends, the count starting by d is min(N, floor((D+w)/P)). Actual timestamps take precedence over these formulas.

| Model delay | Earliest start relative to end | Next 20 main frames ended by decision | At least one camera started by decision |
|---:|---:|---:|---:|
| 44 ms | −4 ms | 0 | 0 |
| 44 ms | −7 ms, wide starts first | 0 | 1 |
| 46 ms | −4 ms | 0 | 1 |
| 48 ms | −4 ms | 0 | 1 |
| 55 ms | −4 ms | 1 | 1 |

A recorded start or end does not specify pixel-level timing or actual network delivery. Neither count alone says an unavailable model output was used. The prediction input and future evaluator are deliberately separate.

## Constructed check

The [window rules](WindowsPlan.md) require a two-second supported history. The fixture uses 50 ms intervals and a first slot at 5 seconds. The 40 inputs are the captures with indices 1 through 40. Index zero establishes support at the left boundary. The next frame's camera messages are already present at decision time. Only the pair identified by each available model message enters the feature history.

At index i the two inner probabilities are i/128 and (i+2)/128. The latest mean is 41/128. The next 20 output means average to 103/256, so the current-only absolute error is 21/256. Moving the last capture one nanosecond beyond the upper edge leaves 19 means and a target of 51/128. That last frame still establishes right support. Changing the future probabilities to zero changes the label but leaves the earlier history and current mean unchanged.

## Failures retained

* The first anchor-edge fixture shifted an entire regular sequence by one period and unintentionally brought the preceding sample exactly onto the anchor. It failed the intended exclusion. The corrected test holds that preceding capture one nanosecond before the slot and changes only the last capture.
* The first evaluator accepted an omitted interior record and a suffix from another recording with identical timestamps. The resulting labels were about 0.40461 and 0.06797, respectively, instead of 0.40234. The evaluator now requires the same in-memory segment, consecutive ordinals and a consistent clock. Both invalid inputs fail. This protects against accidental misassociation within one process. It does not authenticate a serialized archive.
* Review identified two blind spots. An invalid terminal pair could look identical to ordinary truncation. Missing and invalid pairs now leave explicit gap markers. An end-time count alone could miss a partial overlap. The evaluator now also counts the earlier of the two camera starts.

## Reproduce and interpret

Run `python3 -IB test_windows.py` in this directory. The [fixture](test_windows.py) feeds the [input constructor](windows.py) in recorded-time order with tied camera messages before predictions. The [evaluator](window_target.py) receives all emitted points including gaps and the original slot, after features are fixed. Only the feature tuple goes to a predictor. A failed ordering check invalidates that segment. The stream must already have independently established timing and camera roles. Never sort a damaged recording into apparent compliance.

No labeled windshield event, real cadence distribution, learned predictor, inference latency or driving outcome was evaluated. [Clearance timing](Clearance.md) is a separate uncertainty about labels.

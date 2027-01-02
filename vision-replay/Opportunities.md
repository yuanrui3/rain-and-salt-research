# Which camera observations disappeared before replay?

Suppose a windshield obstruction makes an image hard to use. An evaluator that starts from model outputs can miss the most interesting time if the recording contains no model message for it. Missing outputs have many possible causes. Counts alone cannot tell us why the record is absent.

## A denominator that improves when a camera fails

Consider [three planned camera opportunities](OpportunityPlan.md). The model names only the first and last pair. Both of those pairs are complete and on time. The synthetic checks reproduced the following hand calculations.

| Change at the middle opportunity | Accepted among model messages | Ready camera pairs among scheduled | Timely outputs among ready pairs | Timely outputs among scheduled |
|---|---:|---:|---:|---:|
| Neither camera fails | 2/2 | 3/3 | 2/3 | 2/3 |
| Wide record flagged invalid | 2/2 | 2/3 | 2/2 | 2/3 |
| Wide record missing | 2/2 | 2/3 | 2/2 | 2/3 |
| Both cameras intact throughout, all model messages absent | Undefined | 3/3 | 0/3 | 0/3 |

Conditioning on ready cameras makes the output fraction rise from two thirds to one, although no additional output arrived. The invalid record leaves even the raw stream lengths unchanged. The missing record changes the length without changing the model acceptance count. A researcher comparing current evidence and history should retain the scheduled denominator and report each stage of exclusion separately.

## Using the offline check

Use [coverage](opportunities.py) after extracting one full segment whose configuration and identity are verified independently. The source and segment are private local tags supplied by the caller. Pass the two streams in narrow, wide order and retain original per-stream order. The [existing extractor](align.py) returns those two streams followed by the model records.

```python
from align import extract
from opportunities import coverage

streams = extract(events)
report = coverage(source, segment, *streams)
```

Without a separate roster the report counts recorded valid and invalid camera rows, split by whether any model message names that ID in the corresponding role. A reference can come from an invalid or unscheduled model record. These counts can expose an unreferenced failure. They cannot reveal how many expected images left no record. The opportunity table is then undefined.

When an independent acquisition schedule exists, supply a final argument `Roster(source, segment, rows)`. Each row is `Expected(main_id, extra_id, deadline_ns)`. The roster must come from outside the recording being tested. Its completeness, role assignments and identity cannot be authenticated by the checker. A shared omission from the schedule and the data could pass undetected. Never backfill the roster from model messages.

* **Camera readiness** requires valid exposures and both recorded messages by the deadline, with at most 10 ms between exposure starts. Counts distinguish missing, invalid, future, delayed and available views. The separate skew count covers pairs that would otherwise be ready.
* **Model coverage** requires an exact ordered pair of IDs. Absent means no such message. Rejected means a matching message failed the [association check](Protocol.md), including camera messages later than the model log time. Accepted rows are divided at the deadline, with equality on time. All availability judgments use recorded times. They do not measure buffer delivery or computation latency.
* **Input limits** include positive integer nanosecond clocks, nonnegative integer frame IDs and strictly increasing streams. Split at resets. A flag failure or an impossible ordering within a record can be counted if the individual clocks remain positive and each stream is ordered. Structural failures halt the diagnostic. A camera-ready pair need not support a valid two-second history.

The result is a retrospective audit. It never feeds predictors, assigns a glass label or substitutes a score for an absent output. For a separate recovery assessment preserve the [independent label and shutter evidence](ReviewScore.md). A model-dependent choice may also have a [later selection time](Selection.md). The existing scoring gate still refuses a segment with no eligible pair.

The [standalone controls](test_opportunities.py) use `python3 -IB test_opportunities.py` from this directory. The ordinary log reader and its command-line defaults are unchanged.

# What can a single log tell us without a camera schedule?

Start with the [offline inventory](inventory_log.py). It counts how many recorded messages from each camera a model message referenced and how many model messages have a valid pair under the [study rules](Protocol.md). The report omits individual identities. Neither count tells us how many images the cameras were expected to produce.

## Try the example without a recording

From this directory, with Python 3.10 or newer, run

```sh
python3 -IB inventory_log.py --example
```

This uses invented events and the standard library. The command output matched the hand calculation for the [planned example](InventoryPlan.md).

| Record | First sample | Middle sample | Last sample |
|---|---|---|---|
| Narrow camera | Valid | Valid | Valid |
| Wide camera | Valid | Invalid flag | Valid |
| Model message | Names first pair | Absent | Names last pair |

Read the JSON in this order.

1. **Check the source.** The example carries `"input": "synthetic"`. Real local input carries `"input": "local"`. That tag identifies the command mode only.
2. **Read the denominator.** Expect `inventory.models` and `inventory.accepted` both to equal 2. This describes two model messages. The frame numbers skip a value, so `inventory.model_gaps` is 1. It counts jumps between messages. It cannot count how many outputs were due.
3. **Check each camera separately.** Expect `narrow.unreferenced.valid` and `wide.unreferenced.invalid` both to equal 1. The invalid view is invisible to a check that starts only from those two model messages. A reference alone does not certify a record as valid.
4. **Leave the schedule unknown.** Expect `"opportunities": null`. The author knows how the example was constructed. The command receives only recorded events. It cannot infer that three pairs were planned or that the invalid flag caused the absent message.

## If you have a permitted local log

Use a compatible openpilot Python environment and a single trusted, complete rlog segment. Confirm the [camera roles](Publisher.md) independently before supplying the flag. Neither the file name nor matching frame numbers establish the configuration. Keep the file local.

```sh
python3 -B inventory_log.py --local /path/to/rlog.zst --narrow-main-wide-extra
```

If the provider supplies a trusted SHA256 value, add `--sha256` followed by that digest. The check covers the exact file bytes before decoding. A digest calculated from the same potentially incomplete file gives no independent evidence of completeness.

The command emits only aggregate JSON on success and suppresses ordinary Python prints from the decoder. Use a trusted decoder. Native libraries, command-line errors and diagnostic logs may still expose local information. Keep terminal output private.

The inventory assumes a schema-compatible decoder. For example, the [extractor](align.py) converts the lane probabilities to a tuple. Four binary bytes containing zeros and ones would then look like four numeric entries. The [separate decoder comparison](Decoder.md) checks the container before conversion. A successful inventory alone cannot validate the original representation.

At the pinned revision, [LogReader.from_bytes](https://github.com/commaai/openpilot/blob/df68acc52d5acbe3cebcd71ff9e20e4064ca56b8/openpilot/tools/lib/logreader.py#L288-L290) passes bytes to a [reader](https://github.com/commaai/openpilot/blob/df68acc52d5acbe3cebcd71ff9e20e4064ca56b8/openpilot/tools/lib/logreader.py#L88-L131) that preserves the default event order. The reader can warn about corruption after collecting a valid prefix. The command rejects empty bytes, treats runtime warnings during construction and iteration as errors and prints counts only after consuming the input. A recording cut exactly between events could still be readable. Check the independent file inventory and [reader agreement](ReaderAgreement.md) before making any comparison.

## How to interpret missing evidence

| What you find | What remains measurable | What stays unresolved |
|---|---|---|
| Camera messages but no model messages | Counts of recorded camera rows and invalid flags | Model acceptance rate, identity of any selected pairs and why outputs are absent |
| Model messages but no wide records | Count of model references missing a wide record | Which images were physically delivered or where the loss occurred |
| Both views and well-formed outputs, no independent glass labels | Association and timing of recorded messages | Whether glass was obstructed or when it cleared |
| Independent labels but missing exposure time near a wipe | Other fully timed and labeled observations | A [recovery interval](ReviewScore.md) whose membership can change |

Use the [separate coverage interface](Opportunities.md) when an independent acquisition schedule exists. Use the [original association command](audit_segment.py) for the timing alternatives on eligible pairs. This inventory never supplies model inputs or authorizes a score. Its [injected reader checks](test_inventory_log.py) do not establish native decoder parity or any driving outcome.

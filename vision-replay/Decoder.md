# When can two readers agree for the wrong reason?

Suppose the first reader reports three lane probabilities, all in range. The second reports four, one of them NaN. Both readers fail the combined test for four usable probabilities. Comparing only that answer loses the difference in lengths.

The [original comparison](ReaderAgreement.md) deliberately ignores the actual values of usable lane predictions. Its [implementation](reader_agreement.py) also reduces each malformed vector to one Boolean. The original checks compared a valid list with malformed alternatives. Our [follow-up design](DecoderPlan.md) adds comparisons between two malformed lists. The distinction matters before comparing model outputs to an obstruction observed on the glass.

## What gets compared

The [extended comparison](decoder_contract.py) records a list's length and whether all supplied entries are finite and in range. The two facts are independent. With no entries, all supplied entries pass the range check and the count is zero. A usable vector still requires four entries.

| First list | Second list | Original comparison | Extended comparison |
|---|---|---|---|
| Three valid entries | Four including NaN | Equal | Different counts and range checks |
| Three valid entries | Three including 2 | Equal | Different range checks |
| Empty | One valid entry | Equal | Different counts |
| Four including −1 | Four including infinity | Equal | Equal under the stated projection |
| Four valid entries | Four different valid entries | Equal | Equal under the stated projection |

Both comparisons matched these hand expectations with injected readers. Neither comparison establishes equality of lane values. Neither supplies a lane position reference or glass label.

The [pinned schema](https://github.com/commaai/openpilot/blob/df68acc52d5acbe3cebcd71ff9e20e4064ca56b8/openpilot/cereal/log.capnp#L1057-L1077) gives the main and extra IDs integer types, the exposure end an unsigned integer clock and the model variant a Boolean. Python can compare 1, 1.0 and True as equal. The extension checks the decoded scalar representation before comparing values. The [event validity flag](https://github.com/commaai/openpilot/blob/df68acc52d5acbe3cebcd71ff9e20e4064ca56b8/openpilot/cereal/log.capnp#L2544-L2549) defaults to true. Agreement on this flag does not show that a writer explicitly supplied it.

## Interpreting the report

* **Per-stream equality** compares the chosen fields within each stream, in original order.
* **Event-kind equality** compares only the sequence of selected message types. It detects the order of tied narrow and wide messages. It cannot distinguish two adjacent records of the same type.
* **Interleaved equality** compares the entire ordered sequence of selected fields. A change to a [camera exposure start](https://github.com/commaai/openpilot/blob/df68acc52d5acbe3cebcd71ff9e20e4064ca56b8/openpilot/cereal/log.capnp#L213-L221) can change this answer without changing event-kind order.

A zero clock is representable. Two readers can agree on it and both fail the subsequent [association filter](Protocol.md). Keep the same bytes for the two readers, preserve input order and inspect every decoder warning. Missing a studied stream blocks the comparison. The test cannot discover a shared omission or prove that a recording is complete.

The [injected checks](test_decoder_contract.py) use the original [invented trace](test_reader_agreement.py). Run `python3 -IB test_reader_agreement.py` and `python3 -IB test_decoder_contract.py` in this directory. The extension rejected out-of-range identifiers and binary containers supplied in place of probability lists. No native reader or recording was used in this extension.

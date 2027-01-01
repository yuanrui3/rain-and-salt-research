# Two readers can agree on counts while decoding different clocks

The [comparison](reader_agreement.py) takes one nonempty byte string and two callable decoders. It compares the selected timing fields both within each stream and in their original interleaving. One side reads the fields directly. The other uses the existing adapter. It returns counts and equality flags only.

Two deliberately constructed changes passed the original aggregate exposure and pairing comparison. Moving one camera's exposure start by one clock unit failed both equality checks. Reversing two camera events with the same message time passed each stream check but failed the interleaving check. That second failure reports a difference in representation. It need not affect causal features after a documented tie rule.

The comparison checks the shape and admissibility of the lane probability vector only. Changing those probabilities to other valid values preserved agreement. Changing model configuration, an extra frame ID or vector validity did not. A missing stream or a corruption warning stops the comparison, including a warning emitted after a valid prefix. Agreement alone does not establish correct decoding or a usable segment.

Run `python3 -IB test_reader_agreement.py` here. [Plan](ReaderPlan.md) and [injected tests](test_reader_agreement.py). **No native reader or recording was used.**

## Source review

At the pinned openpilot revision the [byte entry point](https://github.com/commaai/openpilot/blob/df68acc52d5acbe3cebcd71ff9e20e4064ca56b8/openpilot/tools/lib/logreader.py#L288-L290) delegates to the local reader. Its [implementation](https://github.com/commaai/openpilot/blob/df68acc52d5acbe3cebcd71ff9e20e4064ca56b8/openpilot/tools/lib/logreader.py#L89-L132) recognizes a compressed stream from its leading bytes, leaves time sorting off by default and issues a warning on a caught event decoding error. Treating that warning as an error prevents a partial prefix from being counted as the full segment. Empty input is excluded before invoking either decoder. This is a source inspection, with native parity still open.

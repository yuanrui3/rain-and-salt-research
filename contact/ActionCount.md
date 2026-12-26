# Counting histories before every map separates

The [state separation test](ActionProbe.md) gives the first depth at which every update map needs its own record. What about shorter continuations? Keep the same optional action and allow any shared word of length at most h, including the empty word. Assume the table and horizon are known. The following count is exact for every finite h.

## What the queries recover

Write E(j) for the [edge label](Horizon.md) of the pair j,j+1 at depth h. Zero means its shared-only difference always vanishes. Write P(j) for the [state label](ActionProbe.md) at the same depth, describing the final action's increment after each shared word.

For a map f the queries recover both the E labels along successive inputs (using zero when the two outputs agree) and the P labels at every output f(i). To get P, start both branches at i and request the extra action. Conversely, the E labels give every shared-only answer by summing successive differences for the requested word. Add the increment from P at the second output if requested. This proves sufficiency even when the query branches start at different inputs.

## A block with two endpoints

For every output edge j make a symbol (P(j), E(j), P(j+1)). Replace the symbol by zero only when its middle entry is zero and both outer labels agree. Such a step contributes no shared contrast and simply repeats the same P label. All other triples keep distinct nonzero identifiers.

If no nonzero symbol occurs along the map, the entire response consists of a single repeated P label. Every such label is attainable by a constant map. Otherwise, the first and last nonzero symbols locate a block. Its nonzero triples fix both endpoint labels at those steps. Any zeros between or outside them repeat the neighboring label, so the block and its placement determine all the responses. Conversely the responses determine that same block and placement. Keeping both outer labels on nonzero symbols matters because identical shared changes can have different action responses.

As in the [terminal count](ShadedWindow.md), the unit-slope part of f selects a consecutive segment of output edges and the clipped ends add zeros. Every block of length k with nonzero ends occurs at every one of the N−k+1 possible starts. With B(k) counting distinct such blocks of the new symbols, the exact number of classes is

    number of distinct P labels + sum over k = 1,...,N of (N−k+1) B(k).

This includes maps whose entire slope is silent. It counts abstract labels and excludes the decoder. Run `python contact/test_action_count.py` to compare this formula with explicit map answers on invented tables.

## A change in class count can fit in the same width

The [site results](ActionCountResults.md) show why the baseline matters. At eight-bit neural site 0, when no shared step is allowed, the optional action increases the class count from 781,815 to 2,976,317. That changes the width from 20 to 22 bits. Allowing up to one shared step raises the baseline to 4,538,223 classes. The extra action now increases it to 4,597,771. Both counts already exceed 2²² and fit in 23 bits. Equality of widths does not allow the original labels to be reused unchanged.

Run `python contact/action_count_audit.py` to verify all paired widths, summaries and the decision against the published integers.

The [reference encoder and byte layout](ActionCodec.md) show how to attain the count and when packing saves space.

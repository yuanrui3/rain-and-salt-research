# When could the evaluator know which frames to use?

Two cameras have both published an image. The evaluator wants to know whether a history ending **now** can predict that the glass will clear. It finds the exact pair in the next model message and feeds only their pixels to its predictor. Even without using the predicted lanes, the evaluator used information from a later message to select its inputs.

## A one-nanosecond example

The [design](SelectionPlan.md) uses invented metadata. Both shutters open at 1.991 s, close at 1.995 s and have recorded messages at 2.000 s. The evaluation cutoff is 2.000 s. Here are the hand expectations.

| How the same pair is identified | Both camera records available | Selection available by cutoff | Earliest evidence time |
|---|---|---|---|
| Independently documented choice at the cutoff | Yes | Yes | 2.000000000 s |
| Model message one nanosecond later | Yes | No | 2.000000001 s |
| Model message 55 milliseconds later | Yes | No | 2.055000000 s |

Rounding down to whole milliseconds makes the first two rows look identical. A retrospective match is useful for explaining an existing output. To test an **earlier** forecast, supply an independent choice record that was available then. If it does not exist, keep that forecast unresolved. Moving the cutoff to the model message changes the lead time and may change which later exposures qualify as targets.

The existing [window builder](windows.py) records model log time as the point's availability, separately from capture end. This example concerns reusing those pairs at an earlier cutoff. It establishes no defect in that builder or in openpilot.

## How to use the diagnostic

1. Establish recording identity, [camera configuration](Publisher.md) and the clock independently. Run the [inventory](align.py) on the **whole** segment and check original stream order with [coverage](opportunities.py) before inspecting a subset. Inventory counters alone do not check monotonic exposure starts or distinguish a reset of the extra ID from a forward jump. A selected pair alone cannot rule out a duplicate elsewhere.
2. Preserve the exact input recipe and a separate record of choices made. Bind each stream to a role before turning observations into sets of [dependencies](WorldModel.md). Two distinct streams can have identical frame numbers and times. A set of parents would survive an exchange of the images.
3. Use [inspect_choices](selection_clock.py) on two ordered tuples of choices and a positive integer cutoff in nanoseconds. The method is either an independent choice with its own evidence or a choice from a model message. For the latter, first require both camera records by that message's time, even when evaluating much later. The selection receipt may be later than the message. This diagnostic assumes a strictly ordered stream of individual choices. Simultaneous batch decisions need their own recipe.
4. Read the two camera statuses and the selection flag separately. A future capture, a finished exposure with a late record and a late choice are different causes. The maximum of the two log times and the selection receipt is the earliest evidence time under the recorded-clock convention. It excludes decoding and computation. A mismatch raises an error. Retain the affected slot and its reason in the study roster.

An on-time pair is only a prerequisite. The same audit must cover every required history item and any other ancestors of the prediction. Check sampling, coverage and elapsed time independently. The [graph example](anchor_inputs.py) uses integer milliseconds. Keep the original nanosecond comparison separate, since flooring both clocks can erase a violation. These tools do not automatically join their inputs. The manifest cannot authenticate pixels, reconstruct actual message delivery, or reveal an undeclared dependency. A model identifier, timing status or eventual review decision must stay out of predictor features.

Run the [synthetic checks](test_selection_clock.py) with `python3 -IB test_selection_clock.py` in this directory. The three evidence times matched the table. The one-nanosecond delay remained detectable even with a cutoff of 2⁶⁰ nanoseconds.

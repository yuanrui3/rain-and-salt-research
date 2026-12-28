# What if part of a surface reading error is shared?

Retrospective sensitivity test. The [eleven synthetic histories](ContactRead.md), labels and independent error results are known. Keep the full eligibility and event audit, exact labels, times 0–12 and restricted times 6–12. Use all four levels at each chosen second. No pilot or engine measurements enter this test.

For each reading allow an unknown integer offset of at most 10 − r µm in magnitude plus an independent bounded integer residual of at most r µm. Use every integer r from 0 through 10. No random noise model. Test four offset groupings.

* Channel. Each command and capacity combination retains a constant offset over time.
* Reset. As above, but allow a separate offset from second 6 onward.
* Frame. All four levels at one time share an offset. It can change freely with time.
* Free. Each reading gets its own offset.

An offset is fixed within its group for a given possible history. Alternative explanations for one record may use different nuisance values. Equal closed endpoints are ambiguous. Each individual reading always has the same ±10 µm range. Treat all channels as comparable in the frame model, which would require actual common calibration.

For each grouping, window, residual and original task, count unresolved differently labelled pairs with every reading, returning the first in sorted order when impossible. Otherwise report the fewest synchronized times that separate every differently labelled pair, the count of optimal schedules and the first in lexicographic order. Require an independent oracle using the archived witness table and explicit integer nuisance search, agreement with the prior independent ±10 µm results at r = 10 and under free offsets, and monotonicity checks. Check equality and the reset boundary on constructed examples. Do not infer eligibility from the selected times or assume any calibration model describes production.

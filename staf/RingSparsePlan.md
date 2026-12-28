# Does one perturbed reading suffice?

Follow up the [five-lamp point-template failures](RingBoxDecode.md). Retain all actual panels, both possible banks, the known unit gain, the eight-bit instrument and ±1% allowance. Count the fewest changed code coordinates needed for a strict wrong order. No change to the templates or the primary decoder.

For each actual and bank material combination report the histogram across all 96 actual panels, including impossibility. Repeat when only vertical readings may change, keeping every other code nominal. Separately count panels that can be reversed by changing exactly one vertical reading and no other code. Where a single vertical reading suffices, report the first such example in instance, history, schedule, site, code order, preferring reference/reference first, with both sets of per-template distances before and after changing it.

Use exact minimum-cost search and verify every finite witness. Independently check all single-coordinate decisions, and verify all counts reachable with unlimited changes against both previous reports. Check at least one case requiring multiple changes if any exist. Verify minimum costs against exhaustive search on small invented integer boxes. Keep failures. Changing a single recorded coordinate is an instrument sensitivity test. It does not model an actual weather perturbation.

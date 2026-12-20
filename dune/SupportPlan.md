# Could deleting a single return hide a conflict?

This follow-up is motivated by the two runs with large adjustments in the [measured comparison](Results.md) and the [height screen](Schema.md). It is exploratory. The earlier run labels and maxima are known. No per-bin deletion counts have been inspected. Freeze the question before reading the source again.

## Fixed geometry and one weak form of apparent improvement

Retain the amended inventory, including all 27 scored runs in their two coverage groups. For each run fix its original common horizontal window, bin edges and initial relief before considering any deletions. Use 64 bins and strict 1% exclusion as primary. Check 32 and 128 bins and strict 0.5% and 2% as separate diagnostics. Never estimate a correction, move a return or select a new horizontal window. The question concerns removing returns from this exact representation.

A remaining supported bin can only have smaller or equal observed ranges after deleting records. Its required adjustment cannot decrease. Consequently no deletion can repair a conflicting bin while retaining support. It can only eliminate the recorded conflict by making the bin unscorable.

For each originally conflicting bin, the minimum number of records whose removal destroys its support is the least of the six original within-bin record counts. Summing those minima across the conflicting bins gives the minimum number of deletions needed to hide every original conflict. The lower bound follows because the six groups in each bin have disjoint records and every conflict needs at least one group emptied. The upper bound empties a smallest group separately in each such bin, breaking ties in initial line order then final line order. Those records belong to no other bin. This construction leaves all originally compatible bins unchanged.

Report original supported and conflicting bin counts, minimum deletions, and surviving supported bins for that construction at each resolution and threshold. If there is no conflict, report zero minimum and preserve all support. If none would survive, explicitly mark the run unavailable after deletion. A hidden conflict is a loss of evidence. It never constitutes a successful fit. A one-record deletion budget is a diagnostic choice. We have no rate model for contamination.

## Verification before replay

Check the formula by exhaustive deletion on small invented profiles with fixed edges and relief. Include ties, unequal group sizes, a bin whose only point is on a shared boundary, multiple conflicts, strict threshold equality, no conflict and loss of all support. Check the deletion witness independently by rebuilding support and intervals on the fixed edges. Reconcile the unmodified outcomes with every row of the earlier derived report. Stop on any mismatch. Publish the plan and invented checks before evaluating the real profiles. The study does not test measurement replacement, window registration, changing normalization, sediment transport or time-step invariance.

## Invented controls and optional replay

Run `python dune/test_support.py` with assertions enabled. The [controls](test_support.py) enumerate all 36,864 deletion subsets across seven small examples, including deletions that leave no supported bin. An independent check constructs the possible changes from every pair of retained endpoints and compares the extrema of those sets. It checks the witness on fixed edges, including a return exactly at an internal boundary. The examples also show why arbitrarily removing an observation is different from the minimum construction.

For example, suppose all initial and final heights in a bin are fixed at 100 except on line 1, which starts at zero and has final readings 0 and 20. Every line has at least two records per visit. Zero change works on all lines. Removing just the zero from the first line's final readings forces a 20-unit change there. The other lines still require zero. A compatible bin has become incompatible at the 1% cutoff, even though it remains supported. In contrast, the minimum construction leaves every originally compatible bin alone.

For a later replay, `python dune/support.py --source < profiles.zip` uses the [pinned source](Results.md#reproduction) and first checks the entire original [derived report](bounds.txt). The [reader](support.py) recomputes the original checks, then independently rebuilds the surviving intervals using explicit internal edges. For every run the output orders resolutions as 64, 32, 128 and the cutoffs as 0.5%, 1%, 2%. Each deletion budget refers to one run and one grid. Never sum budgets across resolutions or cutoffs. A record may occur in several diagnostics.

An [offline check](check_support.py) takes that derived report on standard input with `python dune/check_support.py --report`. It checks counts and strict threshold decisions against the earlier maxima. At a higher cutoff the set of conflicting bins is a subset of the previous set. The cost must fall by at least the number of bins lost and stay unchanged if none were lost. Also, cost plus surviving support cannot exceed the smallest original retained count among the six profiles. In each conflict the cheapest count is at most the count in any particular profile, and each surviving supported bin needs one record from that profile.

The last column of the recount indicates runs left without any support under the minimum construction. It overlaps the one-record and multiple-record categories. Aggregate totals cannot certify the identity or origin of a measurement. The source replay checks the exact witness separately.

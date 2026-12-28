# Which observations distinguish a lost record from a changed surface?

Suppose we know that one of eleven invented histories occurred. **Reading the four surface levels at seconds 6 and 9 suffices to tell whether changing storage capacity shifted any individual level by more than 10 µm.** Even a complete record of signed hit-minus-miss differences cannot answer that question. Adding 40 µm to both branches leaves the difference unchanged.

The same two readings cannot tell us when the action ceased to have a measurable effect. In one history the action never changes the surface. In another the hit-minus-miss effect briefly reaches +11 and −11 µm at seconds 2 and 3. Both histories return identical surface levels from second 6 onward. The timing of the query matters here, just as it does for [brief material differences](../penalties/TransferLight.md).

## What the test identifies

We reused the eleven [synthetic cases](Evidence.md) observed through second 12. The four shorter records lack that common endpoint. Each complete case contains a hit and a miss under both ample and limited storage. All have the same contact and storage events. The object lifts between seconds 3 and 4, and the limited hit queue evicts its record at second 6. We kept all event checks on the complete input.

The queries below identify a label from this known dictionary. The loss label is the original full decision on the ample branch, including whether the response was ever resolved and whether monitoring ended too soon. The capacity label asks whether any same-command level differed by more than 10 µm between policies at seconds 6 through 12. These labels refer to the underlying exact histories.

| Desired label | Different-label pairs | Full levels, earliest minimum schedule | Number of minimum schedules | Signed differences alone |
|---|---:|---|---:|---|
| Exact history | 55 | 2, 6, 9 | 9 | Impossible |
| Ample-branch loss | 34 | 2, 5, 9 | 28 | 2, 5, 9 |
| Capacity shift | 30 | 6, 9 | 6 | Impossible |

Each time in the table is in seconds. At each selected time the observer gets all four levels or the two signed differences. With exact observations the event metadata alone resolve none of the listed pairs. Restricting the clock to second 6 onward makes the first two tasks impossible even with all levels. The capacity test still succeeds.

## What measurement precision changes

Allow each observed level to differ independently from its underlying integer value by at most e µm. Two levels have overlapping possible readings when their gap is at most 2e. Two signed differences can overlap at gaps up to 4e because each subtracts two uncertain readings. The bounds include equality. Times and channels have independent errors in this diagnostic.

* At e = 3, the four levels can still identify all eleven histories. Signed differences can no longer identify the loss label. The 11 µm excursion can be hidden by the 12 µm overlap allowance.
* At e = 5, a 10 µm capacity offset and no offset can share readings. Exact history identification fails, but both cases have the same capacity label under the strict threshold.
* At e = 10, the two-time capacity test still works in this dictionary. The loss label cannot always be recovered.

For each pair with different labels, mark every time at which at least one observed channel has disjoint intervals. A schedule is sufficient exactly when it includes a marked time for every such pair. If any pair has no marked time, taking more readings on the same clock cannot help. We minimized the schedule length by tracking the sets of separated pairs and checked all minimum schedules by direct enumeration.

## Evidence boundary

These sparse schedules cannot establish the labels of an arbitrary new history. They cannot replace collision and release evidence, synchronized event identifiers, separate retention logs or independently sampled surface response. In the [isolated solver pilot](PilotResults.md), permanent deformation was imposed and no image was rendered. That pilot supplies no evidence about the lifetime of a visible mark. None of its measurements entered this dictionary.

[Plan](ContactReadPlan.md) · [Calculation](contact_read.py) · [Independent check](test_contact_read.py) · [All 90 conditions](contact-read.txt). Each row gives the task, view, error, first eligible second, different-label pairs, unresolved pairs, minimum length, number of minimum schedules, earliest schedule and first unresolved pair. The signed and level views each receive their own stated readings.

[Which errors share an offset?](ContactBias.md) · [What can we certify outside this dictionary?](ContactBiasBounds.md) · [Could an effect have returned?](ContactBiasLoss.md)

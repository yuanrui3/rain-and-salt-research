# A correct disappearance time need not be identifiable

**The four-micrometre recording identified the original bracket.** Through second 12, every compatible pair of height series put the final observed loss between seconds 8 and 9, with three seconds of follow-up after the first unresolved reading. That was the [primary test](ResolutionPlan.md).

Taking rounded readings literally gave the original decision in all 45 comparisons. Yet two of those decisions were ambiguous. With 16 µm spacing and observations through second 12, the same stored readings also allowed a loss between seconds 9 and 10 or insufficient follow-up to confirm a loss.

## Every compatible outcome

An integer t means a bracket from t to t+1 seconds. Follow-up lasts from t+1 to the last second shown. C means right censoring at that final observation. No case admitted a never-resolved history. The nine windows are prefixes of one invented trace.

| Last second | Original | 1 µm | 2 µm | 4 µm | 8 µm | 16 µm |
|---:|---|---|---|---|---|---|
| 4 | C | C | C | C | C | C |
| 5 | C | C | C | C | C | C |
| 6 | C | C | C | C | C | C |
| 7 | C | C | C | C | C | C |
| 8 | C | C | C | C | C | C |
| 9 | C | C | C | C | C | C |
| 10 | C | C | C | C | C | C |
| 11 | 8 | 8 | 8 | 8 | 8 | 8, C |
| 12 | 8 | 8 | 8 | 8 | 8 | 8, 9, C |

The four finer spacings each gave nine unique decisions. The coarsest gave seven unique decisions and two ambiguous matches. A unique C says only that no compatible record confirmed a final loss by the end of monitoring.

## A concrete ambiguity

At 16 µm spacing, 1008 µm represents all integer heights from 1000 through 1015 µm. A hit and miss stored as 1008 and 1008 could have equal heights or actual values 1015 and 1004. Their differences are 0 and 11 µm. Only the latter exceeds the 10 µm resolution threshold.

After second 8, choose equal heights throughout, introduce the 11 µm difference at second 9 alone, or introduce it at second 12 alone. All three choices reproduce the same stored heights. They give the three outcomes in the last cell. The [archive](rounded.txt) includes both height series for every ambiguous outcome, including the shorter window.

This is an information limit for the given bins and known baseline. It does not imply that the physical mark actually rebounded. Contact release and storage eviction are separate [validated events](Evidence.md). No game or field time was measured.

See [methods](ResolutionMethods.md). Run `python contact/rounded.py`, `python contact/audit_rounded.py` and `python contact/test_resolution_report.py` from the repository root.

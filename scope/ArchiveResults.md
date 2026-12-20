# Three error averages left all nine drift rankings unresolved

**The full archive distinguishes all nine comparisons. None of those strict rankings follows from three aggregate mean squares alone.** Every reduced interval includes zero. Allowing for the printed precision left the same nine comparisons unresolved. The measured results still stand. The missing quantity in the reduced report is the interaction between weather order and update schedule.

[Design published before reducing the archive](https://github.com/yuanrui3/rain-and-salt-research/blob/89f40149d94b8b59f67559f2009f313301e6d7d2/scope/ArchivePlan.md) · [Full measurements](../penalties/weather.txt) · [Derivation](Margins.md)

## What was removed?

We took the four coefficient magnitudes from each published `modes` row, squared them, and reconstructed three mean squares. They summarize the four prediction errors, the two errors in the weather response and the two errors in the schedule comparison. We asked how much the weather response could change between update schedules given only those three numbers. We used no mean absolute errors. Each normal contributes one squared Euclidean distance per site.

The intervals cover arbitrary real residual fields with the same sample weights and the same three aggregates. They ignore limits on ice thickness, unit normals and dependencies between fitted methods. They describe lost information. They are neither confidence intervals nor bounds on natural weather. Each actual ranking was known before this retrospective check. We reused the [original synthetic comparison](../penalties/README.md) without fitting or generating more histories.

## How to read the tables

Each comparison gives the RMS drift of `both` relative to the named comparator. Lower means less sensitivity to update timing. Printed uses the archived drift directly. Fixed treats the four coefficient magnitudes as exact decimals, then keeps only the three aggregates. Outer allows a change of half a unit in the last printed place of each magnitude, with zero as a lower limit. We enumerated all 16 corners of that box, without using the printed drift to shrink it.

Disjoint intervals establish a strict ranking. Equal singletons tie. All other overlaps, including contact at one endpoint, leave the ranking unresolved. We made decisions on exact squared values before rounding. The second table gives RMS intervals rounded outward to 14 decimal places. Printed drift uses the original 11 decimal places with trailing zeros. Ice thickness uses millimetres. Roughness and normal error are dimensionless.

For ice, the measured drift fell from 0.00127917 mm with `main` to 0.00117838 mm with `both`. The fixed intervals run from zero to about 0.00451 and 0.00437 mm respectively. They permit either ranking. For the coarse roughness and normal controls the fixed interval is exactly zero, so `both` could tie that control or do worse. An unresolved strict ranking need not allow a reversal.

| Channel | Comparator | Printed | Fixed | Outer |
|---|---|---|---|---|
| ice | main | lower | unresolved | unresolved |
| ice | scaled | lower | unresolved | unresolved |
| ice | coarse | higher | unresolved | unresolved |
| rough | main | higher | unresolved | unresolved |
| rough | scaled | higher | unresolved | unresolved |
| rough | coarse | higher | unresolved | unresolved |
| normal | main | higher | unresolved | unresolved |
| normal | scaled | higher | unresolved | unresolved |
| normal | coarse | higher | unresolved | unresolved |

| Channel | Method | Printed drift | Fixed low | Fixed high | Outer low | Outer high |
|---|---|---:|---:|---:|---:|---:|
| ice | main | 0.00127916669000 | 0.00000000000000 | 0.00450944598675 | 0.00000000000000 | 0.00450944601160 |
| ice | both | 0.00117837516000 | 0.00000000000000 | 0.00436956149264 | 0.00000000000000 | 0.00436956151729 |
| ice | scaled | 0.00130162679000 | 0.00000000000000 | 0.00457227369930 | 0.00000000000000 | 0.00457227372416 |
| ice | coarse | 0.00041013394000 | 0.00000000000000 | 0.00064115846509 | 0.00000000000000 | 0.00064115849325 |
| ice | step60 | 0.00000000000000 | 0.00000000000000 | 0.00000000000000 | 0.00000000000000 | 0.00000000002829 |
| ice | limit | 0.00000000000000 | 0.00000000000000 | 0.00000000000000 | 0.00000000000000 | 0.00000000002829 |
| ice | endpoint | 0.00149570897000 | 0.00000000000000 | 0.00533075007836 | 0.00000000000000 | 0.00533075010317 |
| ice | history | 0.00180161363000 | 0.00000000000000 | 0.00679188244848 | 0.00000000000000 | 0.00679188247307 |
| ice | schedule | 0.00100250895000 | 0.00000000000000 | 0.00334932100415 | 0.00000000000000 | 0.00334932102922 |
| rough | main | 0.00066049414000 | 0.00000000000000 | 0.00177320292246 | 0.00000000000000 | 0.00177320294847 |
| rough | both | 0.00076980421000 | 0.00000000000000 | 0.00176043647383 | 0.00000000000000 | 0.00176043650056 |
| rough | scaled | 0.00069781260000 | 0.00000000000000 | 0.00176956410267 | 0.00000000000000 | 0.00176956412893 |
| rough | coarse | 0.00000000000000 | 0.00000000000000 | 0.00000000000000 | 0.00000000000000 | 0.00000000002829 |
| rough | step60 | 0.00000000000000 | 0.00000000000000 | 0.00000000000000 | 0.00000000000000 | 0.00000000002829 |
| rough | limit | 0.00000000000000 | 0.00000000000000 | 0.00000000000000 | 0.00000000000000 | 0.00000000002829 |
| rough | endpoint | 0.00064284100000 | 0.00000000000000 | 0.00183172549781 | 0.00000000000000 | 0.00183172552356 |
| rough | history | 0.00079639856000 | 0.00000000000000 | 0.00183654388483 | 0.00000000000000 | 0.00183654391153 |
| rough | schedule | 0.00069018644000 | 0.00000000000000 | 0.00174264382987 | 0.00000000000000 | 0.00174264385615 |
| normal | main | 0.00010193238000 | 0.00000000000000 | 0.00026237558337 | 0.00000000000000 | 0.00026237560957 |
| normal | both | 0.00012033767000 | 0.00000000000000 | 0.00028327394594 | 0.00000000000000 | 0.00028327397254 |
| normal | scaled | 0.00010608044000 | 0.00000000000000 | 0.00026385101411 | 0.00000000000000 | 0.00026385104047 |
| normal | coarse | 0.00000000000000 | 0.00000000000000 | 0.00000000000000 | 0.00000000000000 | 0.00000000002829 |
| normal | step60 | 0.00000000000000 | 0.00000000000000 | 0.00000000000000 | 0.00000000000000 | 0.00000000002829 |
| normal | limit | 0.00000000000000 | 0.00000000000000 | 0.00000000000000 | 0.00000000000000 | 0.00000000002829 |
| normal | endpoint | 0.00010466948000 | 0.00000000000000 | 0.00030052676558 | 0.00000000000000 | 0.00030052679129 |
| normal | history | 0.00012394357000 | 0.00000000000000 | 0.00037641749551 | 0.00000000000000 | 0.00037641752098 |
| normal | schedule | 0.00010438234000 | 0.00000000000000 | 0.00026715185140 | 0.00000000000000 | 0.00026715187763 |

## Independent checks

Run `python -B scope/test_reduced.py` then `python -B scope/reduced.py` from the repository root. The [first calculation](reduced.py) uses rational arithmetic, the aggregate bounds and integer square roots for display. A [separate integer calculation](reduced_check.py) works in half units of the last decimal place. It checks the fixed endpoints from the original coefficients, obtains the outer endpoints by monotonicity, and checks every displayed digit and decision. All 27 rows passed the drift consistency tolerance of 3 × 10⁻¹¹. The [fabricated tables](test_reduced.py) include strict rankings, overlaps, a printed tie and corruptions.

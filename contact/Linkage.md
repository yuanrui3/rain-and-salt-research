# Bounding the size of a persistent mismatch

[Plan](LinkagePlan.md) · [Weights and witness](linkage.txt) · [Calculation](linkage.py) · [Checks](test_linkage.py)

The [previous construction](RegistrationMix.md) moved 78 stamped rows by one centimetre each. Could fewer moves reverse the table and neural ranking at 3, 7 and 8 seconds with the same wrong site IDs throughout? We held both branches’ full depth histories fixed. Seven and eight seconds have identical error matrices.

**At least 44 rows must move.** We mixed the table minus neural normal error gaps at 3 and 7 seconds in one-percentage-point increments. A simultaneous win for the neural method must also be a win on every mixture. The first mixture reaching the strongest lower bound put 9% on three seconds. We penalized moved rows and checked the resulting assignment bound on every allowed link. With at most 42 moves, even the upper bound on the mixed gap failed the threshold. Any permutation using only axial neighbours moves an even number of rows.

None of the 101 selected weighted solutions beat the threshold separately at both times. That left the interval 44–78. A [local exchange](LinkageSwap.md) closed it.

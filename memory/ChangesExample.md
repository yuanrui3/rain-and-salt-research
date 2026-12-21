# One extra threshold can keep a history stable

Consider four histories on two invented nights. Each entry is a reading in **quarters** of the full range. At a cut the reading goes to the higher code. We need opposite weather orders to have different codes on each night within each replay.

| Night | Order | Fine reading | Coarse reading | Codes with cuts 1,3 | Codes with cuts 1,2,4 |
|---|---|---:|---:|---|---|
| A | Rain first | 0 | 1 | 0 → 1 | 0 → 1 |
| A | Cold first | 1 | 4 | 1 → 2 | 1 → 3 |
| B | Rain first | 2 | 3 | 1 → 2 | 2 → 2 |
| B | Cold first | 4 | 1 | 2 → 1 | 3 → 1 |

Round each cut up to the next observed value, keeping a cut already on an observation. This preserves all comparisons. Multiple cuts at the same value are unnecessary for separation or for minimizing the number of changing histories.

Fine A forces a cut at 1. Coarse A needs a cut among 2, 3 and 4. Fine B needs 3 or 4, and coarse B needs 2 or 3. With just one more cut it must be 3. Every history changes code.

To keep the rain-first history on B stable, avoid 3. This forces both 2 and 4. The other three histories must still change. Rain-first A spans the mandatory first cut. The other two histories run between 1 and 4, and coarse A requires those endpoints to have distinct codes. Three changes are therefore optimal at any precision.

**Counting how often a label changes and how far it moves give different answers.** The two-cut solution has four changes and total movement four. The three-cut solution has three changes and total movement five. Label movement has no units of physical frost. Each history receives equal weight no matter how many thresholds it crosses.

This illustration was selected from small constructed logs to show the trade-off. Run `python -B memory/test_changes.py` to reproduce the table and the [partition checks](ChangesPlan.md).

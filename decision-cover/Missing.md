# Does a missing forecast change the recommendation?

Sometimes a missing scenario cannot change the choice, yet deleting it changes the choice. Take three scenarios of weights 1, 2 and 3. Trip A always fails. Trip B fails on the first two scenarios and succeeds on the third. Suppose the first scenario is unavailable, but it has identical predictor inputs to the second on both trips. Its predictions are therefore known. With all six units of probability weight, B succeeds on exactly half, so the rule selects home. Delete the unavailable scenario and B appears to succeed on three fifths. This recommendation is impossible under every consistent completion.

## Which actions are still possible?

Keep the [same choice rule and input partitions](Replacement.md). One member supplies a success bit for each of two trips. A missing member loses both bits. For each trip, an input group with any known response has that response throughout. Give each unobserved group zero for the lower success weight and one for the upper. Keep total weight W fixed. Write the resulting ranges as [a,x] for A and [b,y] for B.

* Home is possible if and only if twice the larger of a and b is at most W.
* A is possible if and only if 2x exceeds W and x is at least b.
* B is possible if and only if 2y exceeds W and y strictly exceeds a.

These statements follow by taking both minima for home or one maximum and the rival minimum for a trip. They require independent freedom to assign unknown groups across trips. Shared hidden constraints could shrink the set. A single possible action identifies the complete decision. This says nothing about the realized success of the trip.

## One unavailable member

[Enumeration](missing.py) compares the bounds with the set of choices over all consistent complete predictions. Each of 25 ordered partition pairs appears with each position masked in turn. Count matching observed rows only once within each such case. Each weight order has 768 incomplete inputs. All 484 complete controls per order recover their original choices. Reversing the weights preserves the summaries.

| Weights | Unique | Of which home | Ambiguous | All three possible | Deletion impossible among unique | Deletion impossible among ambiguous |
|---|---:|---:|---:|---:|---:|---:|
| 1,2,3 | 610 | 211 | 158 | 18 | 66 | 6 |
| 2,2,3 | 606 | 147 | 162 | 12 | 96 | 12 |
| 1,3,5 | 620 | 153 | 148 | 36 | 28 | 8 |

The last two columns count when deleting and renormalizing chooses an action outside the entire set. In ambiguous cases even a choice inside the set can fail to match the actual completion. Always abstaining on a missing member would forgo every unique decision in the table. A system requiring a complete forecast may still need to reject the packet for other reasons.

[Can we choose which prediction to request next?](Queries.md)

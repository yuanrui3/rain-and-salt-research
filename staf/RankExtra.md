# An extra bit can save a byte

Without an exact gain, the shortest fixed record with a binary context label needs **eight raw readings**. For example, add position 42 to positions 2, 3, 4, 22, 32, 41 and 61 and keep the one-step flag. That takes 65 bits, or nine bytes with independent whole-byte padding. Allowing two metadata bits instead brings the cost down to **58 bits**, or eight padded bytes.

## Why seven readings and a flag fail

For each of the 58 possible seven-position records we found either a context that can match itself or three contexts that can each match both others. A self-match defeats any label of that context. A triangle needs three distinct labels because any two vertices may be confused. The [report](rank-extra.txt) counts the first obstruction found in each graph. Nine records returned a loop and 49 returned a triangle. A graph can have both, so the nine loops do not count all records with self-matches.

For the original seven readings, contexts 0, 2 and 13 form a triangle. The report gives a working three-label assignment in context order. The [calculation](rank_extra.py) verifies the witnesses by direct code comparisons and a separate interval sweep. It also checks all equal-label pairs for the proposed assignment.

## One more reading

Of the 171 attempts to add one reading to the three earlier binary designs, four succeeded. Position 42 or 43 repairs the first design. The other two designs accept just one of those positions each. This establishes the minimum with a binary label because [even full context](RankGraph.md) cannot bring the count below seven raw readings. The [plan](RankExtraPlan.md) did not enumerate all eight-position designs.

These are costs of fixed-width fields for one synthetic record. They exclude decoder storage and allow no change of positions after seeing a label.

[Which three labels should we store?](RankSchedule.md)

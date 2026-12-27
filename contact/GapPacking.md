# How many bits describe an endpoint relation?

On a code range from 0 to N, [six tight bounds](GapChunk.md) describe a feasible relation between the first and last readings. Counting those bounds independently includes many impossible tuples. At N = 255 an index into the distinct relations needs **43 bits** instead of 51 for six separate fields and a presence bit.

## Counting distinct relations

Write the tight endpoint intervals as [a,b] and [c,d] with widths p = b−a and q = d−c. Without further constraints the last minus first reading ranges from c−b to d−a. Raise the lower difference bound by i and lower the upper one by j.

Both cuts independently range from zero through min(p,q). A larger lower cut would exclude either b or c as an endpoint, and a larger upper cut would exclude either a or d. Conversely these bounds ensure all four endpoints remain attainable. The cuts cannot cross since 2 min(p,q) ≤ p+q. Every intermediate integer difference is attainable in the original rectangle. Thus the resulting six extrema recover the origins, widths and cuts uniquely.

The number of distinct relations including empty is

    1 + Σₚ Σ_q (N+1−p)(N+1−q)(min(p,q)+1)².

Both widths run from zero through N. Any two distinct relations can be distinguished by fixing both external readings to a pair belonging to exactly one relation. This argument allows arbitrary boundary tests. It does not establish the cost for a restricted sensor.

| Cap | Indexed bits | Separate fields |
|---:|---:|---:|
| 2 | 7 | 15 |
| 16 | 20 | 33 |
| 255 | 43 | 51 |
| 1,023 | 55 | 63 |
| 65,535 | 91 | 99 |

The [index](gap_packing.py) orders nonempty relations by widths, origins and cuts, reserving zero for empty. It keeps one cumulative count per first width. For a fixed first width it sums the second-width counts by splitting at the first width, using sums of squares and cubes below it and an arithmetic progression above. Binary search recovers the widths. Integer division recovers the remaining fields. The table and arithmetic are additional work. The figures are fixed-width payload costs for one relation with known cap.

The [plan](GapPackingPlan.md) and [counts](gap-packing.txt) include exhaustive checks against literal sets through cap five and sampled round trips at larger caps. With [unit error](GapRelative.md) a change of coordinates permits much smaller summaries. The count establishes the minimum fixed width for the full relation alphabet, without requiring every relation to occur in a given trajectory model.

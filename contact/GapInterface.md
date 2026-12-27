# Four bits decide whether two histories can still agree

A compressed trajectory need not answer every question about its endpoints. Suppose we only need to know whether two candidate signals can give the same readings, even after we join more observations at either end. For the [unit-error model](GapRelative.md), **four bits per segment suffice when both boundary types are known**. Recovering the exact endpoint relation instead needs five bits in the worst case with the same side information.

The finite test fixes the first and last local types, which specify the signed gap and the range of shifted readings. Two segments are equivalent for this decision if every compatible prefix and suffix gives the same feasibility answer. For each pair of types we enumerated endpoint relations, including empty, and compared answers for all attainable context sets.

| Boundary types | Different relations | Different decision patterns |
|---|---:|---:|
| Both codes equal and interior at both ends | 21 | 2 |
| Gap +1 at both ends | 13 | 13 |
| Largest count across all type pairs | 21 | 13 |

When the two codes agree, no surrounding trajectory can force a different reading at that stamp. With gap one either reading can be forced. The [direct four-bit construction](GapReset.md) explains the difference.

All 20,531 compatible relation joins agreed with the six-bound calculation. Replacing either operand by an equivalent relation preserved the decision pattern of the result. Counting three extra bits per boundary label brings the two separately fielded layouts to 11 and 10 bits. The earlier seven-bit relation format omitted both labels. These figures assume a known convention for the coordinate origins at shared stamps and exclude metadata and any lookup tables.

See the [plan](GapInterfacePlan.md), [enumeration](gap_interface.py) and [all interface counts](gap-interface.txt). The comparison covers arbitrary lengths and the seven admissible local types with each limit in {1,2}. A conflict at an inadmissible reading makes the entire path infeasible.

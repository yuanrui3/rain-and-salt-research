# Packing the split points after a choice

The [registered comparison](Results.md) charges four bytes per interior boundary. The paired condition takes 31,684 shared bytes by that rule. The existing [ordered integer format](../ordered-save/README.md) has a payload length fixed by the count and integer width alone. For these 7,921 strictly increasing interior boundaries that means 20,827 bytes, saving 10,857 bytes **once per shared table**. Every saved cell still occupies two bytes.

| Condition | Records | Raw bytes | Packed bytes | General lower bound (bytes) | Low bits |
| --- | ---: | ---: | ---: | ---: | ---: |
| original | 2,218 | 8,868 | 6,332 | 6,187 | 20 |
| separate | 2,781 | 11,120 | 7,810 | 7,645 | 20 |
| paired | 7,922 | 31,684 | 20,827 | 20,288 | 19 |

For n interior boundaries, the number of possible ordered lists is the number of ways to choose n distinct positions from 2³²−2 interior grid points. A fixed-length byte code that can store every such list must have at least that many byte strings. The general lower bound is the smallest integer B with 256ᴮ at least this large. This bound need not apply if the decoder knows how the particular table was generated or can recompute it.

This retrospective accounting uses the [published packing function](../ordered-save/ordered.py) without altering the experiment. The count, width and format are supplied externally on both sides. The [tests](test_boundary_cost.py) check lengths and two readers on constructed lists, including lists with the observed counts. They do not pack the actual experimental boundaries or measure access time, expanded memory or disk savings for the game.

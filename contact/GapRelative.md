# A small summary when reading error is at most one

At each reading subtract the first candidate's code and add one. An admissible reading now lies in 0…2 even when the original codes span 0…255. The [general index](GapPacking.md) for this range needs seven bits. With both boundary codes of the first candidate included, the total for byte inputs is **23 bits**. Adjacent segments must use the same candidate as their origin at the shared reading.

Let x and y be the candidate codes, g = y−x and s the shifted reading. The errors are s−1 and s−1−g. With code cap N the allowed range of s is

    max(0, g, 1−x) ≤ s ≤ min(2, 2+g, N+1−x).

For consecutive limits A and B the allowed change in s lies in both [−A,A] and [Δg−B,Δg+B]. These bounds permit exactly the same [joins](GapChunk.md) as absolute readings. The seven-bit relation alone suffices to join already formed segments sharing one stamp. When appending a new transition the previous candidate codes or their gap and local range must also be available.

## Which relations actually arise?

With integer limits one or two, there are seven possible nonempty local types for N ≥ 2. Gaps ±2 and ±1 give one interval each. At gap zero the interval may be full or trimmed at either boundary. Larger gaps are impossible. Arbitrary input strings permit any next type. We followed each state consisting of a terminal type and an endpoint relation, appending all possible types and both candidates' limit choices.

| Readings | New nonempty states | New nonempty relations |
|---|---:|---:|
| 1 | 7 | 5 |
| 2 | 76 | 50 |
| 3 | 49 | 9 |
| 4 | 0 | 0 |

All one-step successors stayed inside the 132 collected states. Their 64 different nonempty relations plus empty still require seven bits for a standalone fixed-width index. A separate guarantee of feasibility would remove the empty symbol. With [known boundary types](GapInterface.md) the decision alone needs fewer bits. We did not measure the cost of providing that guarantee or of maintaining a smaller codebook.

The first implementation accidentally imposed zero error on the second candidate when constructing the local bounds. Both paths using those bounds agreed, but an independent absolute-reading enumeration rejected the first singleton comparison. After restoring the missing unit allowance, both closures matched literal transcripts through length four at cap two. The seven local types also agreed at caps 3, 16 and 255. See the [plan](GapRelativePlan.md), [closure and literal audit](gap_relative.py) and [corrected counts](gap-relative-checked.txt). The experiment allows arbitrary code strings. A particular neural surface may produce fewer relations.

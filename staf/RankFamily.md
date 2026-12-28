# Could different readings make a different flag work?

**Only three of 58 minimum designs work with one bit. All three require the same question.** They must distinguish one solver step from both four steps and continuous replay. This holds even when the flag can depend jointly on schedule and observation time.

We enumerated the seven-position records that would work if the decoder knew both time and schedule. For each of these 58 designs we connected contexts whose opposite histories could give identical readings, following the [fixed-record analysis](RankGraph.md). In 55 cases the graph could not be split into two groups with every edge crossing between groups. Even the best binary label for those positions leaves a possible ambiguity.

For the remaining three, the only working partition puts contexts 0, 3, 6, 9 and 12 on one side and all others on the other. These are exactly the one-step contexts. Changing which side is called one makes no difference. The [report](rank-family.txt) lists the side excluding context zero.

## Independent checks

One search branches on the first uncovered constraint and excludes earlier alternatives. Another tracks outstanding constraints as bits and deduplicates completed position sets. Their lists agree. For every edge we checked an explicit gain and two candidate rows directly. For all three successful records we separately inverted the byte cells and checked that every possible match crosses the chosen partition.

The [plan](RankFamilyPlan.md) and [implementation](rank_family.py) use a single set of raw positions independent of the label. The result concerns this finite synthetic bank. A different error bound, a decoder that knows the material, adaptive positions or a flag computed from the observed readings would pose different problems.

[What changes if the decoder lacks the exact gain?](RankUnknown.md)

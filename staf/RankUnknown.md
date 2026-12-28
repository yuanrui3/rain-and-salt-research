# Holding gain fixed does not tell the decoder its value

Suppose a capture uses one gain for every reading. If the decoder knows that gain, it can rule out an alternative history that would require a different gain. If all it knows is that the gain lies between 0.999 and 1.001, both explanations remain possible. The second test allows two different gains for one observed record, each constant across the entire panel.

| Equal metadata required | Seven bytes, shared gain | Seven bytes, unknown gain | 64 bytes, shared gain | 64 bytes, unknown gain |
|---|---:|---:|---:|---:|
| None | 1,396 | 1,562 | 4 | 37 |
| One-step flag | 0 | 10 | 0 | 0 |
| Time and schedule | 0 | 0 | 0 | 0 |

Entries count timed pairs of opposite weather orders admitting at least one identical observation. The seven bytes are the [earlier fixed selection](RankGraph.md). The first failure with the one-step flag compares AB row 58 with BA row 441. Both have the flag off. The [report](rank-unknown.txt) gives exact gain witnesses and row indices (96 times time index plus candidate index).

**Changing the seven positions cannot save a single bit.** Of the [58 designs](RankFamily.md) that worked with full context at shared gain, 42 still work with full context. None works with a binary label of that context. Every other seven-position design already failed with shared gain, which remains an allowed case.

## Two checks

Start both gains at their smallest values. If the lowest possible byte on one side exceeds the highest possible byte on the other, raise the second gain just enough to reach that byte. Every feasible pair above the old lower bounds must satisfy the new ones too. Each increase reaches a new byte boundary. The process ends with a witness or exceeds the gain limit.

For both fixed records a second check partitions the first gain at every rounding boundary, including the upper endpoint. On each cell the first panel has fixed attainable byte ranges. The second gain must lie in the intersection of the intervals that meet them. The two tests agreed on all pairs surviving a preliminary check of individual readings.

The [plan](RankUnknownPlan.md) and [code](rank_unknown.py) hold the candidate bank fixed. The gain is a nuisance parameter in a synthetic identification problem. No gain distribution or real sensor accuracy is assumed.

[Can an extra reading repair the flag?](RankExtra.md)

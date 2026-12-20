# When does the order of averaging matter?

The [alignment experiment](OffsetResults.md) reported that three of sixteen fixed-site positions passed the full reversal rule. A closer look at the same [saved differences](offsets.txt) shows that **every position passed the pooled part**. Only the number of tiles passing together changed the binary decision. This distinction applies to the measured errors on the eight synthetic tiles. It says nothing about visible quality.

## What survives any common weighting of positions?

A reversal means that the compact basis increased individual endpoint loss E and decreased interaction loss I relative to the sixteen maps. We write Δ for compact minus full. At each position we averaged the eight tiles equally. These are the smallest and largest of the sixteen resulting differences, in millionths of squared normal error, rounded to four decimal places.

| Held fixed | Minimum ΔE | Maximum ΔE | Minimum ΔI | Maximum ΔI | Positions with both pooled signs | Positions also meeting the tile count |
|---|---:|---:|---:|---:|---:|---:|
| Sites | +0.6345 | +1.8747 | −0.9760 | −0.1207 | 16/16 | 3/16 |
| Blocks | +0.6722 | +2.0206 | −1.0672 | −0.0727 | 16/16 | 8/16 |

Suppose every tile uses the same nonnegative weights over the sixteen positions, summing to one. Form each tile's weighted mean of losses, then average the tiles equally. These two linear averages commute. The result is a convex combination of the sixteen pooled differences. Each component must stay between its own minimum and maximum, so both pooled signs survive **every such weighting**. All margins exceed the tie tolerance of 10⁻¹² in the original units.

This retrospective calculation uses no new material evaluations. It does not cover weights chosen separately for each tile or averages of normal vectors before computing loss. Only the fixed-site comparison keeps the reference locations unchanged.

## Why the tile count has no such guarantee

Counting a tile requires both signs at once. The full decision needs at least seven of eight tiles as well as both pooled signs. Here are two exact examples where counting before and after averaging gives opposite answers. Every normal lies within 0.6° of vertical. The examples illustrate the rule independently of the measured codec.

Use the four branch signs s = (−1,+1,+1,−1). For an integer k define

- x(k) = 2k/(k² + 1)
- z(k) = (k² − 1)/(k² + 1).

These coordinates satisfy x(k)² + z(k)² = 1. At each endpoint use reference (0, s x(300), z(300)) and control (s x(360), 0, z(360)). For the candidate choose either a shared tilt (x(200), 0, z(200)) on all branches or a signed tilt (s x(200), 0, z(200)). The target interaction is nonzero.

In both cases the candidate has higher E because z(200) is smaller than z(360) and the squared endpoint distance is 2 − 2 z(300) z(k). In I, the common vertical displacement cancels. The reference contributes the same 16 x(300)² to all three losses. The control adds 16 x(360)². The shared candidate adds zero and the signed candidate adds 16 x(200)².

If a fraction p of positions for a tile use the signed candidate, its average I is lower precisely when p < (x(360)/x(200))², ignoring the numerical tie band. That threshold lies strictly between one quarter and one half. All examples below clear the band.

| Allocation of signed tilts | Tiles passing at each position | Positions passing | Tiles passing after averaging losses |
|---|---:|---:|---:|
| Rotate two exceptions across all eight tiles | 6 | 0/16 | 8/8 |
| Alternate one exception between the same two tiles | 7 | 16/16 | 6/8 |

Number positions and tiles from zero. In the first example, position j assigns signed tilts to tiles j and j+1 modulo eight. Each tile is exceptional one quarter of the time. In the second example, position j assigns a signed tilt to tile j modulo two. Two tiles are exceptional half the time. The pooled inequalities hold at every position in both examples.

Run `python texture/test_averaging.py` for the [rational constructions](test_averaging.py) and their checks against the original floating-point loss and decision code. Run `python texture/test_ranges.py` for the [independent check](test_ranges.py) of the reported ranges and counts.

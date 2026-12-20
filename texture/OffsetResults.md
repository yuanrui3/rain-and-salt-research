# A sampling check for the frost comparison

**Moving the compression grid alone changed the decision.** With the measurement sites fixed, three of sixteen grid alignments met the rule for worse individual endpoints but a better weather-by-action interaction. The other thirteen included the original corner, where five of eight tiles counted. The [published protocol](https://github.com/yuanrui3/rain-and-salt-research/blob/2ab412de3516260d60e1c988559bfe84a6f9df15/texture/OffsetPlan.md) asked whether the failure held at every alignment. It did not.

In the [original replay](InteractionResults.md), the 64 probes on each synthetic tile were sixteen texels apart along each axis. Every probe landed in the upper left corner of a 4 × 4 compression block. A different block origin could change which neighbours share a palette with the same physical point. A different measurement site could also see a different ridge. We separated these effects using the [alignment protocol](OffsetPlan.md).

## What changed?

- **Fixed sites.** We measured the same texels, but moved the compression grid relative to them. Each probe occupied every possible local position once. All frost inputs, reference normals, source maps, channel ranges, basis directions and weights stayed fixed.
- **Fixed blocks.** We kept the encoded maps and moved each probe within its original block. We recomputed the reference normals at the new positions. This secondary comparison mixes material variation with local position in the block.

We reused eight synthetic tiles and all 512 training nights at the two-second time step. Each history has a parked branch and an idling branch with automatic defrost. The signed interaction measures how changing the order of rain and cold changes the action response. The two quantities scored were the mean squared error of individual endpoint normals (E) and of the signed interaction of normals (I). The cross term C captures cancellation or reinforcement, with I = 4E + C.

![Counts by row and column in the compression block](offsets.svg)

## Reading the two decisions

Differences are the clear-anchored three-direction basis minus sixteen independently encoded maps. A tile counts if ΔE is positive and ΔI is negative, with differences within 10⁻¹² treated as ties. The rule also requires these two inequalities after averaging over the eight tiles. At least seven tiles must count.

The range describes counts over the sixteen positions. The next column counts positions that met the whole rule. The last five columns describe a separate calculation. We averaged losses over positions within each tile before counting tiles and applying the same rule. The three differences are means over all positions and tiles, in unscaled squared units.

| Fixed | Count range | Positions passing | ΔE | ΔI | ΔC | Tiles after averaging | Rule after averaging |
|---|---:|---:|---:|---:|---:|---:|---|
| sites | 4–8 | 3/16 | +1.32235e-06 | -5.03226e-07 | -5.79262e-06 | 8/8 | yes |
| blocks | 3–8 | 8/16 | +1.32256e-06 | -5.58764e-07 | -5.84901e-06 | 8/8 | yes |

The order of averaging matters. With the sites fixed, four to eight tiles counted at any one position. When we averaged the losses for each tile across positions first, all eight tiles met both inequalities. The latter result describes an average over alignments. It does not replace the original failed comparison or guarantee a reversal on a particular grid.

When we moved the probes instead, eight positions passed. These two experiments have different reference samples. Only the fixed-site test isolates a change in block alignment. Neither layout required a repair. No result here establishes a visible difference or a change in game performance.

The [numeric report](offsets.txt) contains all phase differences, pooled differences and decisions. Each range line reports the minima of the higher E, lower I and joint counts, then their maxima and the number of positions passing. The two repair counts are out-of-disk normals and clamped roughness values. These positions reuse the same nights, site neighbourhoods and maps. They are a sensitivity check. They do not represent sixteen new trials or estimate a frequency for real surfaces.

## Verification

The [block reader](origins.py) compares sampled coding with a full-map shift, encoding and inverse shift. All target blocks are interior. The [scorer](offset_scores.py) checks the original corner against the earlier three methods for every phase, including an uncompressed interpolation control. That control must be invariant to moving the grid at fixed sites. For every comparison the scorer also checks the loss decomposition with an alternative calculation. The [report reader](check_offsets.py) rebuilds decisions from the printed phase differences. The tolerance is 10⁻¹² before scaling.

Run `python texture/test_origins.py` and `python texture/test_offset_scores.py` for the toy controls. Run `python texture/offset_scores.py`, `python texture/check_offsets.py` and `python texture/offset_figure.py` to reproduce the scores, table and figure from the repository root.

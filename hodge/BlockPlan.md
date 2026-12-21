# Does the stamp survive a change in texture layout?

In the [earlier illumination study](PairLightResults.md), coding a mean and half difference preserved the effect of a stamp better than coding two normal maps separately. That comparison used a spatial transform over the entire patch. A texture sampled in small blocks gives a different set of neighbours to each texel. Can the same change of coordinates still help? Does moving the patch by one texel within its allocation change the answer?

This is a retrospective experiment on the same synthetic film, with the decision fixed before encoding these normals in blocks. It does not study how to acquire both branches in a running game. Both full precision maps are available at encoding time. The [earlier storage calculation](Storage.md) counted bytes alone. This experiment measures reconstruction error.

## One change at a time

Take the [same full precision references](pair_light_score.py) at 2, 8, 12, 14 and 16 seconds. Retain the analytic, table and neural materials separately. Each material is its own reference. Keep both exact roughness maps. Use these three [representations](PairPlan.md) of two unit normals at each of 221 sites.

* **Chart** stores the two coordinates of each normal in a fixed angular chart, one two-channel texture per branch.
* **Linear** uses the same chart and stores the mean and signed half difference instead.
* **Arc** uses the spherical midpoint and transports the half step to the chart pole. This secondary control changes the geometry at equal cost.

For each representation write two unsigned BC5 textures with the [existing CPU palette search](../texture/blocks.py). Map the first site index to x and the second to y. Allocate 20 by 16 texels to each 17 by 13 patch. Put the first texel at (0,0) for the primary test. Repeat for all 16 origins in {0,1,2,3}² including that first placement. Extend the nearest edge texel to fill the unused area. Both textures use the same origin. Decode and crop to the original sites before inverting the representation. No bilinear texture filtering, mipmaps, atlas neighbours or movement of physical sites.

For each texture and channel store the unpadded minimum and maximum as little-endian binary32. Use those rounded endpoints to map samples into [0,1], clipping to the interval. If the endpoints coincide encode zeros and reconstruct the stored minimum. Pack the four endpoints in low X, low Y, high X, high Y order followed by the twenty blocks, increasing x fastest. Each block stores channel X then Y. Use the existing encoder's endpoint candidates and tie rules and ideal interpolation in double precision. See [Microsoft's BC5 layout](https://learn.microsoft.com/en-us/windows/win32/direct3d10/d3d10-graphics-programming-guide-resources-block-compression#bc5). This CPU model does not test a specific GPU.

Each texture costs 320 bytes plus 16 bytes for channel ranges. The pair costs **672 bytes** even on a clear surface. The origin, shape and representation are fixed design choices in each comparison. No adaptive selector, per-visit origin or free base normal map. Each placement is reported separately. The earlier 476-byte pair is a whole-patch code. Byte counts alone cannot tell us which is more accurate or cheaper to sample.

## Decision

Use the analytic material at eight seconds. Compare Linear against Chart at (0,0). Require lower RMS error in the signed change in reflected intensity in all four original combinations of illumination and observation width. The two widths are centre and 5 mm. The two groups contain the eight in-plane lamps and the four off-plane lamps. Use an absolute tie tolerance of 10⁻¹². A tie or loss in any comparison defeats the primary claim. A separate robustness claim requires passing at **every** origin. Report the number of passing origins, including (0,0), and the range of Linear minus Chart response errors per combination. Also count strict reversals relative to (0,0), with ties separate. An origin is a layout control, not an independent specimen.

Keep the [original scoring order](PairLighting.md). Shade the decoded normals with the unchanged roughness at each texel before averaging over the footprint. For each lamp and the 165 interior sites, subtract the unmarked intensity from the marked intensity, then subtract its full precision counterpart. Pool squares across sites and lamps within each group before taking the square root. Include endpoint intensity error, both-map normal error and signed normal response error over all 221 sites. Compare to the earlier outgoing Split results at their original byte cost, descriptively only. Keep all ties, nonzero responses on static controls and clipping counts. Report the same outcomes for all materials and visits and for Arc versus Linear. Do not pool across materials to overturn the primary decision.

## Validity

Require positive finite reconstructed z and unit length to 10⁻¹². Require a second, scalar reader to recover every site and channel to absolute tolerance 10⁻¹² without the writer's palette or reshape logic. Check the direct storage layout using constructed distinct channel and block values, edge placement, constant channels, padded and truncated streams, plus all three angular reconstructions. Verify the 5 mm computation by the earlier independent quadrature. Reproduce the original whole-patch controls before making claims. Withhold a comparison on any failed check, preserving the failing case. Report payload sizes, not installed size, runtime or perceptual quality.

Before measurement run `python -B hodge/test_block_pair.py` and `python -B hodge/test_block_score.py` on constructed inputs. After the plan is published use `python -B hodge/block_score.py` for the full report. No new weather histories, calibration or training split.

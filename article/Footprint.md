# When an error in a normal map helps its neighbour

*A research note on compressing the visible effect of an action*

Take two views of a drying film at eight seconds. In one history a stamp touched the film. In the other it did not. A player might examine the mark closely or see it from farther away. Can the same texture preserve the change in reflected light at both scales?

On one synthetic patch we changed only the palette indices in an existing pair of block-compressed normal maps. We used the geometric change in the normals, without supplying any light directions to the encoder. At a square footprint 5 mm wide the change reduced lighting error in 85 of 96 comparisons. In 71 of those wins, error at the centre went up. The two textures still occupied 672 bytes together. This is evidence of a trade-off on one example. It gives no estimate of visual quality in a game.

## What the comparison measures

At each of 221 registered sites let n₀ and n₁ be unit shading normals without and with the stamp. We store the mean and signed half difference of their two-dimensional angular coordinates. Each field occupies a 20 by 16 BC5 allocation holding a 17 by 13 patch. The pair costs 640 bytes for the blocks and 32 bytes for the scaling ranges. Both branches are available at encoding time. The unchanged roughness inputs are supplied separately. See the [layout and reader checks](../hodge/BlockPlan.md).

We evaluate the lighting at each site using the local normal and roughness. For each lamp, subtract the unmarked intensity from the marked one. Subtract the same response computed from the uncompressed pair. This gives a signed error field. We average it over a square footprint centred at each of 165 interior sites before taking the root mean square across those sites and the lights in one group. Both methods use the same footprint. Negative and positive errors can cancel within it.

The comparison covers three versions of one material, sixteen placements relative to the 4 by 4 compression blocks and two groups of light directions. The analytic, lookup table and neural versions each use their own uncompressed reference. These 96 comparisons share inputs. They do not represent 96 independent scenes.

## The failure that motivated the experiment

We first compared the paired representation with storing each branch separately in the same angular chart. At the original corner, the paired representation improved three of four lighting measures. It [lost the fourth](../hodge/BlockResults.md) by about 0.00000233 RMS under the in-plane lights at 5 mm. The centre sample favoured it. Ignoring the weight of padding copies changed some palettes at other placements but [reversed none of the 64 comparisons](../hodge/PadResults.md).

For a vector of errors e at one lamp and an averaging matrix W, the sum of squared filtered errors is

    ‖W e‖² = Σᵢ Gᵢᵢ eᵢ² + 2 Σᵢ<ⱼ Gᵢⱼ eᵢ eⱼ,     G = Wᵀ W.

The first term alone lets boundary sites carry different weights. In the second term a pair with opposite signs can reduce error. We split the pair products by whether they shared a texture block. Across the three materials, there were four reversals from a centre win to a footprint loss. The diagonal term preserved the centre winner in all four. [Adding within-block products](../hodge/CoherenceResults.md) reversed each one. The remaining products did not reverse them back. This identifies terms of the measured error. It does not establish why the encoder made those errors.

## An offline change with the same decoder

Replace the lamp errors by a matrix E whose rows are errors in the three-dimensional normal change n₁ − n₀. Use the 5 mm weights (1, 14, 1) / 16 along each axis. At site i a candidate palette choice adds a vector d to one row. Its exact change in the sum of squared filtered errors is

    2 d · (G E)ᵢ + Gᵢᵢ ‖d‖².

An offline encoder can therefore test alternatives locally. We tried the eight choices for each of 442 scalar indices in the signed half difference, visiting each index once. The other texture and every palette endpoint stayed fixed. We accepted an improvement only when the mean squared error fell by more than 10⁻¹⁸. The [independent replay](../hodge/test_refine.py) checks the update against direct full-loss evaluation on constructed inputs. We have no global optimality guarantee.

A control retaining only the diagonal of G changed no indices in any of 48 payloads. The full objective changed 128 indices on the original analytic pair. Its pointwise normal response error rose from 0.002273 to 0.007091 RMS even as averaged lighting error fell in both light groups. [The primary lighting test passed](../hodge/RefineResults.md). The two controls had identical bytes here, so beating both is one comparison.

![Centre and footprint changes on each material](../hodge/refine.svg)

## How far does the improvement extend?

For square widths up to the site spacing, each bilinear average is quadratic in width. Squaring and subtracting gives a polynomial of degree at most four. We [isolated the roots](../hodge/WidthResults.md) using the stored binary intensities as exact inputs. This lets an isolated tie fail a strict test even if a coarse sweep misses it.

| Material | Comparisons | Won at 5 mm | Won at 5 mm but lost at centre | Won throughout 4–6 mm | Won throughout 0–10 mm |
|---|---:|---:|---:|---:|---:|
| Analytic | 32 | 28 | 24 | 24 | 4 |
| Lookup table | 32 | 29 | 24 | 28 | 5 |
| Neural | 32 | 28 | 23 | 24 | 5 |
| All | 96 | 85 | 71 | 76 | 14 |

The two light groups at the original analytic corner both improved throughout 4–6 mm. Under in-plane lights the improvement disappeared again beyond about 9.82 mm. A wider average need not monotonically favour the new encoding. A single map intended for both close inspection and distant views needs evaluation across that range.

## What earlier work already supplies

[High Quality Normal Map Compression](https://doi.org/10.2312/EGGH/EGGH06/095-101) investigated changes of sampling distribution, rotation and differential encoding for 3Dc. [Direct binary search for halftoning](https://www.imaging.org/common/uploaded%20files/pdfs/Papers/1999/RP-0-93/1782.pdf) provides a precedent for changing local discrete choices to reduce filtered error. [LEAN Mapping](https://userpages.cs.umbc.edu/olano/papers/lean/) stores filterable statistics of normal distributions to model specular highlights. [Pharr and colleagues](https://arxiv.org/abs/2407.06107) study filtering after shading with stochastic texture sampling.

Our narrower question is whether a geometric objective on a **paired action response** transfers to the lighting response across a continuous range of measurement widths when only the existing indices can change. We measure that transfer by shading first and averaging the resulting intensities deterministically. The local update, block format and use of filtered error each have precedents. We make no claim of priority for the combination.

The next independent test needs different contact geometries, light and view directions, camera footprints and a production encoder. The current CPU tests cover no hardware performance, temporal filtering, moving camera, human judgement or storage beyond the two normal maps.

# The paired block format failed the original placement test

**12 of 16 layouts** gave lower response error with Linear than with Chart in all four comparisons. The primary test failed. The robustness test failed.

We encoded a pair of maps, one showing a stamp on a drying film and the other showing the same film without the stamp. Each map contains 221 shading normals, the directions used to calculate reflected light. The geometry, material samples and lighting stayed fixed while we moved the maps within the texture blocks. We used the [same synthetic replay](PairLightResults.md) as before.

## Where the patch starts

Each texture block covers four by four texels. Moving the start of a patch inside that grid changes which neighbours share a palette. The [protocol](BlockPlan.md) places the same 17 by 13 sample grid at each of 16 offsets in a 20 by 16 allocation. Both maps use the same offset. These placements are related measurements of one patch.

![Differences in response error across 16 placements for each of four lighting and sampling conditions.](block.svg)

**Chart** encodes each normal separately in an angular coordinate system. **Linear** stores the mean and signed half difference in that coordinate system. **Arc** stores a spherical midpoint and a transported half step. We decode the two branches, restore their original roughness values, illuminate both and only then calculate any footprint averages. The signal is the intensity with the stamp minus the intensity without it.

The primary comparison uses the analytic material at eight seconds. Each entry below gives the difference between two RMS errors in this signal, Linear minus Chart, multiplied by 1,000. Negative favours Linear. Comparisons use the unrounded values, with an absolute tie tolerance of 10⁻¹² before scaling. Width is in millimetres and zero means centre sampling. The first group contains eight in-plane lights, the second four off-plane lights.

| Width | Lamps | At origin | Minimum | Maximum | Reversals | Ties |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | plane | -0.25479785 | -1.18708015 | 0.04432491 | 1 | 0 |
| 0 | outside | -0.78686097 | -1.32918530 | -0.25255619 | 0 | 0 |
| 5 | plane | 0.00232814 | -0.92581712 | 0.14814592 | 12 | 0 |
| 5 | outside | -0.53452832 | -1.03995840 | -0.09666127 | 0 | 0 |

At the original placement Linear reduced three of the four errors. For the 5 mm footprint under in-plane lamps it increased error by about 0.00000233 before scaling. That small loss sufficed to fail the stated test. Moving the patch reversed that comparison in twelve layouts. Under the off-plane lamps Linear won at both widths in all sixteen layouts. These counts describe sensitivity to placement on one patch. They give no estimate of how often one method wins in a game.

## How the earlier format compares

Each BC5 pair uses 640 texture bytes and 32 bytes for channel ranges. The earlier Split transform uses 476 bytes for two entire fields and their borders. The following values are RMS errors multiplied by 1,000. The first two score normals on 221 sites. The last four measure the error in the signed intensity response over the 165 interior sites. BC5 uses the original offset (0,0) here. The two byte budgets and the operations needed to read the maps differ.

| Representation | Bytes | Endpoint normal | Response normal | Centre plane | Centre outside | 5 mm plane | 5 mm outside |
|---|---:|---:|---:|---:|---:|---:|---:|
| Chart | 476 | 3.13998088 | 4.33290857 | 4.73863308 | 3.03367318 | 3.59623929 | 2.34715500 |
| Chart | 672 | 2.21689501 | 3.08963500 | 3.43450857 | 2.38749780 | 2.64174235 | 1.81493418 |
| Linear | 476 | 3.06260354 | 2.18863848 | 2.79193531 | 1.72293314 | 2.14140855 | 1.35025244 |
| Linear | 672 | 2.38949505 | 2.27270090 | 3.17971072 | 1.60063683 | 2.64407049 | 1.28040586 |
| Arc | 476 | 3.06259119 | 2.18866995 | 2.79195659 | 1.72295462 | 2.14142314 | 1.35027081 |
| Arc | 672 | 2.38949022 | 2.27277189 | 3.17973322 | 1.60068073 | 2.64409053 | 1.28044562 |

## Other visits and materials

A layout passes if the first named representation strictly reduces response error in all four comparisons against the second. A reversal is a strict switch in direction for one combination of width and light group relative to that combination at (0,0). We count reversals and ties across 64 comparisons per row. Passing layouts are counted out of 16. Each material uses its own uncompressed maps as references.

| Time | Material | Comparison | At origin | Passing layouts | Strict reversals | Ties |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | analytic | Linear vs Chart | fail | 0 | 0 | 64 |
| 2 | analytic | Arc vs Linear | fail | 0 | 0 | 64 |
| 2 | table | Linear vs Chart | fail | 0 | 0 | 64 |
| 2 | table | Arc vs Linear | fail | 0 | 0 | 64 |
| 2 | neural | Linear vs Chart | fail | 0 | 0 | 64 |
| 2 | neural | Arc vs Linear | fail | 0 | 0 | 64 |
| 8 | analytic | Linear vs Chart | fail | 12 | 13 | 0 |
| 8 | analytic | Arc vs Linear | fail | 0 | 0 | 0 |
| 8 | table | Linear vs Chart | pass | 14 | 3 | 0 |
| 8 | table | Arc vs Linear | fail | 0 | 1 | 0 |
| 8 | neural | Linear vs Chart | pass | 13 | 6 | 0 |
| 8 | neural | Arc vs Linear | fail | 0 | 21 | 0 |
| 12 | analytic | Linear vs Chart | fail | 0 | 0 | 64 |
| 12 | analytic | Arc vs Linear | fail | 0 | 0 | 64 |
| 12 | table | Linear vs Chart | fail | 0 | 0 | 64 |
| 12 | table | Arc vs Linear | fail | 0 | 0 | 64 |
| 12 | neural | Linear vs Chart | fail | 0 | 0 | 64 |
| 12 | neural | Arc vs Linear | fail | 0 | 0 | 64 |
| 14 | analytic | Linear vs Chart | fail | 0 | 0 | 64 |
| 14 | analytic | Arc vs Linear | fail | 0 | 0 | 64 |
| 14 | table | Linear vs Chart | fail | 0 | 0 | 64 |
| 14 | table | Arc vs Linear | fail | 0 | 0 | 64 |
| 14 | neural | Linear vs Chart | fail | 0 | 0 | 64 |
| 14 | neural | Arc vs Linear | fail | 0 | 0 | 64 |
| 16 | analytic | Linear vs Chart | fail | 0 | 0 | 64 |
| 16 | analytic | Arc vs Linear | fail | 0 | 0 | 64 |
| 16 | table | Linear vs Chart | fail | 0 | 0 | 64 |
| 16 | table | Arc vs Linear | fail | 0 | 0 | 64 |
| 16 | neural | Linear vs Chart | fail | 0 | 0 | 64 |
| 16 | neural | Arc vs Linear | fail | 0 | 0 | 64 |

At each control visit we counted positive RMS values before applying a tie tolerance. Signals include three materials and four measurement conditions. The response errors also span three representations and all 16 placements.

| Visit | Nonzero signals | Nonzero response errors | Maximum signal | Maximum error |
|---|---:|---:|---:|---:|
| 2 s | 0/12 | 0/576 | 0 | 0 |
| 14 s | 0/12 | 0/576 | 0 | 0 |
| 16 s | 0/12 | 0/576 | 0 | 0 |

We counted negative and zero light dot products, then negative and zero half-vector dot products, in that order. Across the 15 uncompressed pairs the counts were 0, 0, 0, 0. Across the 720 reconstructed pairs they were 0, 0, 0, 0. Clipped samples remained in the scores.

## What was verified

A [second reader](block_reader.py) checked both texture channels and reconstructed normals at every site. A separate quadrature checked the footprint averages. The [score archive](block.txt) retains the normal errors, light errors, signal sizes, clipping counts and decisions. The [comparison archive](block_baseline.txt) includes endpoint errors for the earlier method and the original BC5 placement. This CPU experiment measures neither hardware sampling accuracy nor runtime or perceived quality.

```sh
python -B hodge/block_score.py > block-check.txt
python -B hodge/block_figure.py | cmp - hodge/block.svg
python -B hodge/test_block_report.py
```

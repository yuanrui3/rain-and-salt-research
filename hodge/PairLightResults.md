# How a compressed stamp changes under light

**The advantage survived shading at eight seconds.** At the same 476 bytes, storing the mean and half difference of two normal maps reduced RMS error in the light response to a stamp by 40.45% to 43.21% across the four primary comparisons. At twelve seconds the methods tied. The size of the improvement depends on which moment we measure.

[Protocol published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/1013de827fe796ce4eb48ffe143503f8bf5cfeab/hodge/PairLighting.md) · [All scores](pair_light.txt) · [Group comparisons](pair_light_decisions.txt) · [Independent audit](pair_light_audit.py)

## What was stored

We replayed a patch of drying film twice, with and without the stamp. Chart stores the two normal maps separately in a fixed angular coordinate system. Linear stores their mean and half difference in those same coordinates. Each method uses the outgoing Split transform and includes the borders. The earlier [normal comparison](PairResults.md) found a 49.5% reduction in error in the signed vector change for this eight-second example.

The decoder has both roughness maps already. We changed only the normals. The 476 bytes cover a pair of normal maps on this 17 by 13 grid. They exclude roughness, the decoder and any cost of obtaining both branches.

## Primary comparison

We applied the [same lighting function](../area-average/Lighting.md) before and after coding and scored the change in scalar intensity at 165 registered interior sites. At each site we subtracted the intensity without the stamp from the intensity with it. A 5 mm measurement averages each lit branch over a square before subtraction. The planar group has eight lamps and the off-plane group has four. We averaged squared errors across sites and lamps before taking the square root.

**Signal** is the RMS magnitude of the uncompressed stamp effect. **Endpoint** scores the individual intensities in the two branches. **Response** scores the error in their signed difference. The first five numerical score columns give RMS × 1,000. The final column gives one minus the ratio of Linear to Chart response errors. We used the unrounded errors for all decisions.

| Time | Lamps | Width | Signal | Endpoint Chart | Endpoint Linear | Response Chart | Response Linear | Response reduction |
|---:|---|---|---:|---:|---:|---:|---:|---:|
| 8 s | Planar | Centre | 98.610760 | 3.343979 | 3.341499 | 4.738633 | 2.791935 | 41.08% |
| 8 s | Planar | 5 mm | 94.141272 | 2.566259 | 2.576377 | 3.596239 | 2.141409 | 40.45% |
| 8 s | Off-plane | Centre | 93.788074 | 2.202370 | 2.117556 | 3.033673 | 1.722933 | 43.21% |
| 8 s | Off-plane | 5 mm | 89.495631 | 1.702384 | 1.664498 | 2.347155 | 1.350252 | 42.47% |
| 12 s | Planar | Centre | 81.287765 | 1.374958 | 1.374958 | 1.944484 | 1.944484 | tie |
| 12 s | Planar | 5 mm | 77.267342 | 1.058238 | 1.058238 | 1.496574 | 1.496574 | tie |
| 12 s | Off-plane | Centre | 75.785352 | 0.611677 | 0.611677 | 0.865042 | 0.865042 | tie |
| 12 s | Off-plane | 5 mm | 72.008252 | 0.463277 | 0.463277 | 0.655173 | 0.655173 | tie |

![The primary comparison under each group and each lamp. All 24 lamp and width differences favour Linear.](pair_light.svg)

Linear won on response error under all 12 lamps at each width, passing the four-group criterion. These observations share one film trajectory. In the planar centre measurement, the response error went from 4.81% to 2.83% of the reference signal. Those are numerical signal ratios. They do not estimate the fraction of an image a player would notice.

For the planar 5 mm measurement, Linear increased endpoint error while reducing response error. An intensity error shared by both branches cancels when the branches are subtracted. This is why a comparison based on the two individual images can give the opposite answer.

## Checks and limits

- With the fitted table and neural material at eight seconds, Linear reduced response error in all eight group comparisons. Endpoint error increased in two of four for the table and four of four for the network. Each method is measured against its own uncompressed material, so these results do not rank the original material fits.
- Changing just the coordinate system from separate slopes to Chart reduced response error by less than 0.08% in every eight-second group. Coding the mean and half difference of slopes instead of coding slopes separately helped in all twelve eight-second groups. Arc, which uses a spherical midpoint, had lower endpoint error and higher response error than Linear in all twelve. Both differences stayed below 2.2 × 10⁻⁸ RMS. The [geometry of the decoder](DecoderResults.md) explains how the output can change even when the stored bytes match.
- At twelve seconds, Linear and Chart tied on both errors in all twelve groups. At two seconds the stamp had not yet happened. The largest individual endpoint RMS error then was 0.005727, yet all response errors were zero. At fourteen and sixteen seconds the film was gone and both errors vanished. No incident or half-vector dot product was zero or negative.
- The [diffuse control](DiffuseControl.md) gives one condition under which normal and light errors scale together. A change in lamp weights alone can break that property. Our main light function includes a nonlinear highlight. The percentages above are specific to the tested material, illumination, sampling areas and times.

This is a synthetic measurement with no sensor noise, exposure, tone mapping, occlusion or perceptual threshold. It does not establish a visible improvement, runtime gain or reduction in game size.

## Reproduction

Run the [full CPU checks](../README.md) or use the following commands at the repository root. The score and decision scripts print to standard output. The audit and report checks read the archived files. The full runner compares both regenerated files and the figure against the archive.

```sh
python hodge/test_pair_light_controls.py
python hodge/test_pair_light_score.py
python hodge/pair_light_score.py
python hodge/pair_light_decisions.py
python hodge/pair_light_audit.py
python hodge/test_pair_light_report.py
python hodge/test_diffuse_control.py
```

The audit checks the uncompressed comparisons against the earlier lighting archive and reconstructs 75 pairs through an independent reader. It verifies the clipping counts, 2,100 score triples and 240 comparisons. The [table](pair_light_table.py) and [plot](pair_light_figure.py) use the same scores.

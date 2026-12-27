# Three lights after rounding

On four previously inspected synthetic normal fields, spacing three lamps evenly in azimuth at 45° from vertical reduced RMS chord error by about 21% compared with the [three high lamps](Five.md). Yet **1,720 to 1,787** nonzero chords per field decoded as zero under the ring. Each field contained 5,248 chords in all, including true zeros. [One-schedule detections](PanelLoss.md) accounted for 31–42% of the reconstructed squared drift. [Changing rounding thresholds](PanelPhase.md) independently between schedules increased expected squared drift in all four fields. This is a comparison of rounded ideal diffuse observations. The four fields reuse the same 164 training pairs.

| Arm | Frost | High RMS | Ring RMS | Five-axis RMS | Ring lost |
|---|---|---:|---:|---:|---:|
| both | byte | .002234 | .001756 | .001446 | 1,720 |
| both | continuous | .002226 | .001762 | .001439 | 1,784 |
| main | byte | .002240 | .001756 | .001453 | 1,724 |
| main | continuous | .002239 | .001760 | .001442 | 1,787 |

The [plan](PanelQuantPlan.md) counts a loss when a chord longer than 10⁻¹² decodes as exactly zero. Both frost settings use byte intensities. Each endpoint is rounded separately before subtraction. Five axes use two extra observations per endpoint. See [all errors](panel-quant.txt), [vector calculation](panel_quant.py) and [scalar replay](test_panel_quant.py).

## Conditioning on a restricted tilt range

All normals had z>1/√2. A unit lamp that must illuminate every normal in this open cap can have at most half its squared length in the horizontal plane. Otherwise a nearly boundary normal leaning away from it faces away. Thus for any three such lamps the sum of squared responses to the x and y basis vectors is at most 3/2. One of those unit vectors has squared response at most 3/4, bounding the smallest singular value by √3/2. The ring attains this limit because its three columns are orthogonal with squared lengths 3/4, 3/4 and 3/2.

A rounded signed response differs from its exact value by at most 1/255. For three lights the Euclidean chord error is bounded by √3 divided by 255 times the smallest singular value, giving 2/255 for the ring. For the five axes, horizontal errors can each reach twice the per-response bound, giving a norm bound of 3/255. These are worst-case guarantees. The five axes had the smallest observed errors despite their looser bound. Neither the conditioning proof nor these four comparisons establishes optimal mean error or visibility of faint changes in a game.

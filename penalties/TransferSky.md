# Combining lights can give the opposite answer to averaging scores

Give an overhead lamp 95% of the intensity and a tilted lamp 5%. Under the [selected storm weights](MassTolerance.md) with continuous frost, the higher training weight increased diffuse drift when both lamps illuminated the surface together. Averaging the two single-lamp squared scores in the same proportions gave a decrease. This holds for all four tested azimuths. A [full-circle check](SkyCircle.md) establishes the same disagreement between them at this mixture. Checking only the endpoints and the halfway mixture would miss every disagreement.

## Why the order matters

Let u and v denote the four-cell contrast in diffuse response at one site under the two lamps. Every normal faced both lamps, so the response is linear in incident light. The simultaneous score at tilted fraction t uses the square of (1 − t)u + tv. A mixture of separate scores instead uses (1 − t)u² + tv². The second exceeds the first by t(1 − t)(u − v)², or equals it. Either training weight can receive the larger increase. Subtracting the two arms can therefore change the ranking.

We kept the fitted outputs fixed. Each site received the same illumination across histories, schedules and storms. The tilted lamps point along (±3,0,4)/5 and (0,±3,4)/5, labeled E, W, N and S. Transfer moves 0.483% of total weight inside one fold. Uniform gives each of 164 pairs equal weight. We kept all 16 sites per pair.

## Where the rankings differ

Each triple gives the direction of the change from lower to higher interaction weight at tilted fractions 0, ½ and 1. H means higher drift and L means lower. The first triple combines light before squaring. The second combines scores after squaring. The next two columns give their interior tie points in the same order. A dash means no interior tie. The last column is the fraction of the unit interval giving strictly opposite directions.

```
byte uniform E HHH HHH - - 0.0000000000
byte uniform W HHH HHH - - 0.0000000000
byte uniform N HHH HHH - - 0.0000000000
byte uniform S HHH HHH - - 0.0000000000
byte transfer E HHH HHH - - 0.0000000000
byte transfer W HHH HHH - - 0.0000000000
byte transfer N HHH HHH - - 0.0000000000
byte transfer S HHH HHH - - 0.0000000000
continuous uniform E HHH HHH - - 0.0000000000
continuous uniform W HHH HHH - - 0.0000000000
continuous uniform N HHH HHH - - 0.0000000000
continuous uniform S HHH HHH - - 0.0000000000
continuous transfer E HLL HLL 0.0823825686 0.0065531871 0.0758293815
continuous transfer W HLL HLL 0.0768625439 0.0064938312 0.0703687128
continuous transfer N HLL HLL 0.1133791133 0.0144812732 0.0988978400
continuous transfer S HLL HLL 0.1234158901 0.0147260116 0.1086898785
```

For example, with the south lamp and transferred weights, the separate scores cross near 1.47% tilted intensity. The simultaneous response crosses near 12.34%. Between them the two rankings differ. These lengths measure sensitivity along four chosen mixtures. They are not frequencies of lighting conditions in nature.

## Checks and scope

The [calculation](transfer_sky.py) formed second moments from exact ratios of the supplied binary64 normals. The simultaneous difference in mean square is quadratic in t. The separate difference is linear. Integer square roots bracketed the crossings. The [test](test_transfer_sky.py) projected the normals directly before taking differences at the three specified mixtures and inside every disagreement interval. It checked repeated roots, constant zeros, endpoint ties and reporting precision. Run `python -B penalties/test_transfer_sky.py`.

The [design](TransferSkyPlan.md) followed the [shared lighting analysis](../normal-geometry/Sky.md) and the storm reweighting result. We used strict signs, unit diffuse response and synthetic inputs. The calculation cannot establish perceptual visibility or predict an outdoor camera response.

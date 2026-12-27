# Changing the rounding thresholds between schedules adds drift

The [default byte drift](PanelLoss.md) was large compared with the difference in the underlying normals. Averaging over rounding thresholds preserved the gap. Changing thresholds independently between schedules increased it further in every field. These are synthetic measurements of the same inputs, with no new fits.

Each entry below is 1,000 times the square root of mean squared chord drift. For randomized thresholds the expectation is **inside** the square root.

| Arm | Frost | Original | Default bytes | Shared thresholds | Separate thresholds |
|---|---|---:|---:|---:|---:|
| both | byte | .1203 | .7370 | .7436 | 2.5145 |
| both | continuous | .0571 | .7200 | .7111 | 2.5105 |
| main | byte | .1019 | .7118 | .6873 | 2.5172 |
| main | continuous | .0553 | .6923 | .6999 | 2.5109 |

## Calculation

Scale the intensity by 255 and round up if its fractional part exceeds a uniform threshold in [0,1). Each lamp has its own independent threshold, shared over sites and weather orders. The schedules either reuse it or draw independently. Rounding is unbiased in this model. For each lamp, combine the four rounding errors with signs (+,−,−,+). The expected squared drift is the original squared drift plus the sum of these combined error variances multiplied by the squared lengths of the corresponding inverse columns and divided by 255². Cross terms vanish by independence between lamps. Sharing a threshold across sites does not require independence between sites because the score averages squared norms.

The [calculation](panel_phase.py) partitions each lamp's threshold interval at the four fractional parts. A [second calculation](test_panel_phase.py) uses the covariance min(a,b)−ab for fractional parts a and b sharing a threshold, and zero across independent thresholds. For identical schedules with byte levels 3.25 and 1.75 the shared variance is zero and the separate variance is 1/2 in squared byte units. See the [plan](PanelPhasePlan.md) and [unscaled scores](panel-phase.txt).

For comparing schedules, keep the thresholds fixed and retain an unrounded reference. The improvement from sharing depends on the covariance and need not hold for arbitrary inputs. A [single lamp](ThresholdSign.md) gives a reversal. In the [precision sweep](Depth.md), aggregate drift passed a 10% tolerance at 15 bits. The vector error needed 18 bits across the same fields. This test does not estimate sensor noise or perceptual flicker.

# What if we match the lamp order instead of taking more readings?

We measured each preview once, using the same lamp order on both visits. This removed the apparent change in every read-only comparison. With saved previews the result depended on whether the frost input was rounded to a byte.

## How far did the measurement move from a simultaneous reading?

Each entry is the square root of expected mean squared error with long sweeps assigned uniformly to 82 of the 164 synthetic training pairs. The learned solver saves the preview. We use the [same two durations](PondDelay.md) on both visits and the same reference at 120 seconds.

| Lamp order, early then late | Byte frost | Unrounded frost |
|---|---:|---:|
| Forward, forward | 0.000712496 | 0.00000118807 |
| Reverse, reverse | 0.000712013 | 0.00000118845 |
| Forward, reverse | 0.000759521 | 0.000268133 |
| Reverse, forward | 0.000757727 | 0.000268133 |
| Mean of both directions | 0.000595946 | 0.00000002453 |

For unrounded inputs, either matched direction beat either crossed direction under **every** allocation of the 82 long sweeps. For byte inputs, each matched direction won on the shuffled measure and both humidity splits. But the difference could reverse under other assignments with the same quota. The [exchange test](PondSwap.md) asks how easily.

The signed average of the two matched measurements is the same as the signed average of the two crossed ones. It costs twice the readings. It beat each matched direction in aggregate for every permitted duration assignment with saved previews. That result depends on these data. Algebra guarantees only that the squared error of the mean cannot exceed the mean squared error of the two measurements. Their gap is one quarter of the squared distance between the measurements.

In the [report](pond-pairing.txt), F and R indicate forward and reverse order. Rows marked rms give the measurement error. Other rows give the first direction's mean squared error minus the comparator's. The last two columns give wins, ties and losses on short and long sweeps at tolerance 10⁻²⁴ in squared units. The [plan](PondPairingPlan.md) and [code](pond_pairing.py) assume deterministic measurements with no sensor noise.

[Planned comparison with whole-pair cross-fitting](CrossFittedClockPlan.md).

[How can a copied endpoint still show a change?](CrossClockChecks.md)

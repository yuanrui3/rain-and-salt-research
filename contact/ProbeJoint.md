# Adding slopes resolves many local collisions, at a cost

We added the two normal slopes to the [roughness lookup](ProbeNoise.md). Each reading must come from one site. We never combine the roughness at one location with the normal at another. Under a one-code error in each channel and one-cell axial uncertainty, eight-bit neural roughness and slopes reduced ambiguous level pairs from **6,502 to 258**. The count sums over 221 neighborhoods. Recovery became unambiguous in 116 neighborhoods.

| Neural input, ±1 per channel | Bits in total | Neighborhoods passing | Ambiguous pairs summed over neighborhoods | Pairs with site completely unknown |
|---|---:|---:|---:|---:|
| Roughness | 8 | 0/221 | 6,502 | 62 |
| Roughness and slopes | 24 | 116/221 | 258 | 60 |
| Roughness only | 24 | 221/221 | 0 | 2 |
| Roughness and slopes | 30 | 219/221 | 2 | 19 |
| Roughness and slopes | 36 | 221/221 | 0 | 1 |

At equal total size, **24-bit roughness alone performed better** on this finite set. One code step is far smaller on that scalar grid. This comparison changes the error scale with precision, so it cannot establish superiority at a fixed physical error. [Perturbing inputs before rounding](ProbeScale.md) changed the ranking. A [reliable site label](ProbeLabel.md) resolves the local ambiguity under the original reading model. The slopes may already be available in a material buffer, but the table charges for every stored channel.

## Why some levels still collide

At eight bits, neural level 1 at site 13 gives (32, 128, 129). Level 2 at site 0 gives (34, 126, 130). The common reading (33, 127, 129) fits both, even with slopes. Without noise the neural vector passed 219 of 221 neighborhoods, and the analytic vector passed all 221. With one-step error the analytic vector also passed 116. In the linear control, the normal stays fixed and adds no information.

Each slope is a normal component divided by its positive vertical component. We mapped [−0.21, 0.21] to [0, 1] before quantization. Two vectors can share a reading when their largest absolute channel difference is at most twice the error bound. We tested every candidate pair and independently enumerated the eight-bit reading sets. The two material evaluators produced identical codes in this sweep.

See the [protocol](ProbeJointPlan.md), [scorer](probe_joint.py), [independent check](test_probe_joint.py) and [all results](probe-joint.txt). The exercise uses fixed phase, discrete levels and calibrated synthetic outputs. No lighting, camera or hardware measurements enter the comparison.

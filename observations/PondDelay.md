# What if the lights take longer in humid weather?

We gave exactly half of 164 weather pairs a longer measurement. Giving those longer measurements to the most humid half increased the error of the averaged light response with packed frost, compared with assigning them to the driest half. The schedule of the measurements mattered even at the same total number of long sweeps.

For every assignment of 82 long sweeps, averaging improved the aggregate squared error over either crossed direction alone. **It still lost to one direction on one individual pair.** The average requires twice as many readings.

## Learned commits with frost rounded to bytes

Each number is RMS error in linear light against the simultaneous 120-second change for the same pair. We subtract dry-first from wet-first, then early from late. FR measures early in forward order and late in reverse. RF swaps the directions. The third row averages their signed responses.

| Measurement | Long in humid half | Long in dry half | Shuffled | Lowest possible | Highest possible |
|---|---:|---:|---:|---:|---:|
| FR | 0.000809049 | 0.000706530 | 0.000759521 | 0.000592235 | 0.000896104 |
| RF | 0.000806841 | 0.000705200 | 0.000757727 | 0.000590789 | 0.000894018 |
| Average | 0.000638380 | 0.000550249 | 0.000595946 | 0.000473019 | 0.000697536 |

The short sweep samples at 90, 110, 130 and 150 seconds. The long sweep uses 15, 85, 155 and 225 seconds. Within each pair the duration stays fixed across histories, previews and directions. Humidity comes from the common weather block. The delay rule is hypothetical. We have no measurements of device latency.

## Comparing like with like

The largest error of the average exceeds the smallest error of either individual direction. Those extremes need different assignments. To compare methods under the same assignment, subtract their per-pair squared errors before optimizing. The largest mean difference, average minus a single direction, was −1.036 × 10⁻⁷ against FR and −1.020 × 10⁻⁷ against RF. Both are negative.

Start all pairs on the short sweep. For each pair compute how much its cost would change on the long sweep. Selecting the smallest 82 changes gives the minimum, and selecting the largest 82 gives the maximum. A separate dynamic program keeps the best and worst costs for each number selected. The shuffled column takes the square root after averaging squared errors over assignments.

With read-only previews the average canceled the apparent change exactly. With learned commits and unrounded frost the largest RMS error of the average was 3.46 × 10⁻⁸. Neither result implies that an average of two readings generally recovers an instantaneous value.

The [report](pond-delay.txt) gives RMS in the first three rows for each condition. The two difference rows use mean squared error. Their final columns count individual losses above 10⁻²⁴ in squared units. The [plan](PondDelayPlan.md) and [calculation](pond_delay.py) concern the same training examples as the [original lighting comparison](PreviewLight.md).

[Could matching the lamp order avoid a second sweep?](PondPairing.md)

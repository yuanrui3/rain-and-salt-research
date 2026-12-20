# Five equal rainfall doses left different recorded surface relief

**Three fixed height predictions could not exactly fit any of the nine soil groups.** Even when each observation could choose its closest prediction, the smallest possible worst error in height standard deviation ranged from 0.095 to 1.045 mm across groups. For surface area ratio, three predictions did fit all recorded values exactly in three groups.

These are descriptive bounds on the values in [Herodowicz-Mleczak et al.'s archive](https://doi.org/10.5281/zenodo.7074990) (2022, CC BY 4.0). The [laboratory study](https://doi.org/10.1029/2022EA002642) describes successive wetting and drying of prepared soil trays. We selected events 4 through 8. Each delivered 20 mm of rain. Total rainfall at these visits ranged from 37.5 to 117.5 mm.

[Design before the first attempt](https://github.com/yuanrui3/rain-and-salt-research/blob/a40397786ff9490194ae95df0c5c58e576d56160/rainfall-memory/Plan.md) · [First attempt stopped at identifiers](Identifiers.md) · [Corrected reader before measurement](https://github.com/yuanrui3/rain-and-salt-research/tree/09dadde5df80db9e15f8cc3a071178dc127bbd87/rainfall-memory) · [Aggregate report](results.txt)

## What the three numbers can explain

Within one texture and preparation, a simulator that always resets a given tray to the same state after 20 mm of rain can have at most three predictions for three trays. We give it access to all five visits to fit those predictions and allow free reassignment. For the first two columns we even let it assign the two measurements separately.

Each table entry gives a minimum worst absolute discrepancy. H is height standard deviation in millimetres. T is actual surface area divided by projected area, dimensionless. For the last two columns we condition on every visit representing all three trays. Each entry there is a pair (H, T) under the same assignment, optimizing one quantity first and the other second.

| Texture and preparation | Free H | Free T | H first (H, T) | T first (H, T) |
|---|---:|---:|---:|---:|
| Loam R1 | 0.155 | 0 | (0.275, 0.010) | (0.325, 0.005) |
| Loam R2 | 0.345 | 0.070 | (0.850, 0.250) | (0.875, 0.205) |
| Loam R3 | 0.650 | 0.110 | (1.390, 0.305) | (1.390, 0.305) |
| Loamy sand R1 | 0.180 | 0 | (0.510, 0.005) | (0.510, 0.005) |
| Loamy sand R2 | 0.570 | 0.045 | (1.480, 0.130) | (1.480, 0.130) |
| Loamy sand R3 | 1.045 | 0.120 | (2.865, 0.385) | (2.865, 0.385) |
| Sandy loam R1 | 0.095 | 0 | (0.150, 0.005) | (0.150, 0.005) |
| Sandy loam R2 | 0.445 | 0.060 | (1.100, 0.190) | (1.100, 0.190) |
| Sandy loam R3 | 0.875 | 0.125 | (1.555, 0.345) | (1.860, 0.335) |

In six groups one assignment could attain both separate conditional minima. In three it could not. For example, sandy loam R3 required at least 1.555 mm in H when optimizing H first. Insisting on the best T increased that minimum to 1.860 mm. This does not establish the actual tray correspondence.

## Scope and verification

The 1,107,540 selected spectral rows repeat geometry. Each of the 45 texture, preparation and visit combinations contained exactly three distinct geometry pairs. We collapsed identical pairs within each cell. The repetition labels were never used to infer tray identity. Two readers agreed on the selected row count and every distinct pair. The [calculation](report.py) checks the free fits by packing and partitioning. It compares the full assignment search with sorted ranks and an independent [rectangle matching test](Matching.md).

With both original CSV files in a separate directory, run `python -B rainfall-memory/report.py DIRECTORY` from the repository root and compare the output with the aggregate report. The default offline tests use invented cases only.

The digits show arithmetic on recorded values. If each height measurement can differ from its true value by at most e mm, only max(0, H − e) is guaranteed as a remaining discrepancy. We lack an independent repeatability estimate. A simulator could distinguish the visits using accumulated dose or event count alone. The archive cannot isolate the causal effect of rainfall order or show that a neural model is required. Topographic roughness does not directly measure optical roughness or shading normals.

# Each complete red sweep admits a consistent correction within 1%

**For each of nine complete red sweeps we found a single correction to the seven readings that meets every angular inequality.** The maximum change needed in the hardest sweep was 0.972761% of a reading. At 700 nm three other sweeps lacked a direction. The primary test found no additional exclusion at 1%.

The [earlier test](../angular-shape/Results.md) let each inequality move each reading separately. The joint test requires a consistent choice within a sweep. This raised the minimum error in six of 30 complete sweeps. It changed **none** of the decisions at 1%, 2% or 5%.

[Design before joint scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/dcbebcced93957f6e70d34aac7addf2244aaf320/joint-shape/Plan.md) · [Per-specimen counts and all sweeps](counts.txt) · [Exact bounds and differences](bounds.txt)

## Where did joint consistency matter?

| Wavelength | Complete | Missing | Positive gap | Maximum joint change | Joint exclusions at 1%, 2%, 5% |
|---|---:|---:|---:|---:|---:|
| 700 nm | 9 | 3 | 1 | 0.972761% | 0, 0, 0 |
| 900 nm | 9 | 3 | 1 | 0.666190% | 0, 0, 0 |
| 1300 nm | 6 | 6 | 4 | 0.595605% | 0, 0, 0 |
| 1500 nm | 6 | 6 | 0 | 12.439887% | 6, 6, 6 |

The largest gap occurred in S3 at 1300 nm and 70° viewing zenith. The separate bound required 0.244826% and the joint test required 0.431883%. The absolute difference remained below 0.2 percentage points. Only one red sweep had incompatible corrections at its separate bound.

| Specimen | Band | Viewing zenith | Separate | Joint | Gap in percentage points |
|---|---:|---:|---:|---:|---:|
| S2 | 700 nm | 60° | 0.165999% | 0.193222% | 0.027223 |
| S2 | 1300 nm | 60° | 0.548277% | 0.575173% | 0.026896 |
| S2 | 1300 nm | 70° | 0.588909% | 0.595605% | 0.006696 |
| S3 | 900 nm | 45° | 0.159174% | 0.165193% | 0.006019 |
| S3 | 1300 nm | 60° | 0.568965% | 0.584958% | 0.015993 |
| S3 | 1300 nm | 70° | 0.244826% | 0.431883% | 0.187057 |

All remaining 24 gaps were exactly zero. Each bound is the smallest permitted maximum fractional change to the readings for that test. Displayed percentages are rounded after comparing exact values.

## What this establishes

A shape constraint can reject a shader family without identifying a suitable material. For the complete red sweeps, the grid constraints alone leave room for a fit. Each sweep can have a different solution. We have yet to establish that the same physically specified reflection law can explain different viewing zeniths. The 1500 nm failures are infrared results. They say nothing directly about visible fidelity.

We revisited the same three specimens after seeing the separate bounds. The 18 incomplete sweeps all lacked a 0° entry. The thresholds do not quantify measurement uncertainty. The experiment tests neither moving geometry nor learned shading detail.

## Verification

The [source replay](measure_joint.py) verifies the original file digests and reproduces the earlier angular bounds before solving. For each complete sweep the [solver](solver.py) returns a feasible set of corrected readings and signed weights that give a matching lower bound. The [checker](check.py) verifies all 127 nonempty subsets and the lower bound exactly, then checks both again with 80-digit arithmetic. The matching bounds certify the optimum without assuming the solver made the right pivot choices.

Each `a:b` in the exact report represents a + b√3. For every complete sweep the two fields give the joint fractional tolerance and its increase over the previous maximum. The counts are grouped by band and specimen. Within each of the separate, joint and added groups, columns refer to strict exceedances at 1%, 2% and 5%. A second implementation recounts them at 96-digit precision.

From the repository root run the first three commands offline. The last command requires the [original files](../snow-angle/Results.md#verification-and-provenance) and recomputes the source-dependent witnesses in memory. The package contains only derived scalar bounds and summaries for these measurements.

```sh
python -B joint-shape/test_joint.py
python -B joint-shape/measure_joint.py
python -B joint-shape/test_results.py
python -B joint-shape/measure_joint.py --source "/path/to/optical measurements"
```

Derived from [Dumont et al. (2021), PANGAEA 935028](https://doi.org/10.1594/PANGAEA.935028), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [full attribution and selection](../snow-angle/Plan.md#source-and-geometry). We converted wavelength units, kept the earlier mask and computed joint error bounds, differences and counts.

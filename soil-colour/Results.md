# Two equal moisture readings can require different spectral ratios

**At 5% tolerance, 2 of 127 repeated moisture readings ruled out a common spectral shape.** These two groups contained six observations. The other 125 repeated groups admitted a fit. We allowed each observation its own brightness and each distinct moisture reading its own colour.

We tested one bare soil sample measured 679 times over five days in Karlsruhe. The probe measured moisture at a depth of 2 cm. The stationary camera used a white reference and the data provide a mean spectrum per image. We tested three bands at 470, 550 and 650 nm. See [the acquisition description](https://publikationen.bibliothek.kit.edu/1000120067/77362035#page=67) and [the plan published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/a697723b93d09018c4218b4de99594bb40da4406/soil-colour/Plan.md).

## Why two records suffice

A brightness multiplier cancels from the ratio of two bands. At the same reported moisture, records 414 and 641 have 470-to-650 nm ratios of about 0.343 and 0.483. To allow 5% relative error in each band, multiply each ratio by 0.95/1.05 and 1.05/0.95 to get its lower and upper limits. The first interval ends at about 0.379. The second starts at about 0.437.

![At 5% tolerance, the intervals for records 414 and 641 are disjoint.](intervals.svg)

These two records set the required tolerance for the whole exact-moisture comparison. Every group fits at 8.5309%, but the two intervals still fail to meet at 8.5308%. These digits describe a numerical boundary in the recorded values. They do not measure sensor accuracy.

## How many readings actually repeat?

| State | Groups | Repeated groups | Records in repeats | Largest group | Minimum tolerance (%) |
|---|---:|---:|---:|---:|---:|
| One shape | 1 | 1 | 679 | 679 | (12.6380, 12.6381] |
| Whole percentage point | 18 | 15 | 676 | 97 | (8.7302, 8.7303] |
| Reported moisture | 506 | 127 | 300 | 5 | (8.5308, 8.5309] |
| Moisture and temperature | 674 | 5 | 10 | 2 | (0.3843, 0.3844] |

The left endpoint fails and the right endpoint fits. The precise moisture reading occurs only once in 379 cases. Including temperature makes 669 of 679 observations unique. Just five groups with two observations each still test a shared spectral shape. The resulting tolerance below 0.4% does not establish that temperature explains the variation.

## Which groups failed?

Each entry gives the number of incompatible groups, with the number of observations in those groups in parentheses. A failure means that at least one band of one observation must exceed the tolerance. It does not mean every observation in that group is wrong.

| State | 1% | 5% | 10% | Triangle only at 1%, 5%, 10% |
|---|---:|---:|---:|---:|
| One shape | 1 (679) | 1 (679) | 1 (679) | 0 (0), 0 (0), 0 (0) |
| Whole percentage point | 14 (672) | 5 (313) | 0 (0) | 0 (0), 0 (0), 0 (0) |
| Reported moisture | 55 (141) | 2 (6) | 0 (0) | 0 (0), 0 (0), 0 (0) |
| Moisture and temperature | 0 (0) | 0 (0) | 0 (0) | 0 (0), 0 (0), 0 (0) |

At these three tolerances a pair of bands sufficed to detect every incompatibility. The exact minimum can still require all three bands. For the single shape across all observations, a cycle through records 184, 414 and 48 sets the bound. The [certificates](products.txt) give the band ratios and original index for each edge. The [summary](results.txt) records bracket endpoints in millionths of relative error.

## What the calculation permits

Each group can have its own vector of three positive band values. Every observation can scale that vector by any positive factor, chosen after seeing the measurement. The scale can absorb an arbitrary common brightness change across the three bands. It cannot change their ratios. We ask how far any individual fitted band must be allowed to depart from the corresponding observation, as a fraction of that observation. The [protocol](Plan.md) gives the exact ratio inequalities.

A bound applies to the measurements in this sample. A fit need not predict any new observation. A group of one always fits. Even an exact moisture match refers to a buried probe reading. The water at the visible surface, illumination spectrum and sensor errors remain potential explanations. Neither time order nor a wetting label enters the grouping. These spectra cannot supply individual grain normals, a specular lobe or evidence that weather history caused a change.

## Data and reproduction

Derived from Felix M. Riese and Sina Keller, [Hyperspectral benchmark dataset on soil moisture](https://doi.org/10.5281/zenodo.1227836), 2018. See the [authors’ description](https://github.com/felixriese/hyperspectral-soilmoisture-dataset/blob/c6710683a9b0802bd2e89b6beb910a71205be428/README.md), [source revision](https://github.com/felixriese/hyperspectral-soilmoisture-dataset/blob/c6710683a9b0802bd2e89b6beb910a71205be428/soilmoisture_dataset.csv) and [CC BY 4.0](https://github.com/felixriese/hyperspectral-soilmoisture-dataset/blob/c6710683a9b0802bd2e89b6beb910a71205be428/LICENSE). We selected the 470, 550 and 650 nm bands and computed new grouped ratios and bounds. These are three wavelength samples. They do not measure display colour or human perception.

The [derived records](products.txt) contain group sizes, the largest product over two-band cycles and the largest product over three-band cycles for each repeated group. A singleton contributes one to both products. For each grouping the edge rows give one cycle attaining the bound, with numerator wavelength, denominator wavelength, original record index and exact ratio. [Offline verification](report.py) checks the certificate against every group, then tests both sides of the reported bracket with integer arithmetic. These checks cannot detect a wrong source column by themselves.

From the repository root run

```sh
python -B soil-colour/test_shape.py
python -B soil-colour/extract.py
python -B soil-colour/test_groups.py
python -B soil-colour/report.py
python -B soil-colour/figure.py
python -B soil-colour/tables.py
python -B soil-colour/test_report.py
```

To verify the source separately, retrieve the [pinned CSV](https://raw.githubusercontent.com/felixriese/hyperspectral-soilmoisture-dataset/c6710683a9b0802bd2e89b6beb910a71205be428/soilmoisture_dataset.csv) outside the repository. Run the following commands with the file path in `SOURCE`. Both readers require the original digest.

```sh
python -B soil-colour/aggregate.py < "$SOURCE" | cmp - soil-colour/products.txt
python -B soil-colour/verify_source.py < "$SOURCE"
```

The [first reader](extract.py) selects bands by name. The [calculation](aggregate.py) checks the inequalities on the original measurements at each tolerance and each global bracket endpoint, including a direct solution for the gains. A [second reader](verify_source.py) selects by column position, checks the band labels, reconstructs the groups and recomputes all winning ratios.

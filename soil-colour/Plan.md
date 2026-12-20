# Can one soil colour per moisture reading explain the measured bands?

## Scope and provenance

A material can change brightness without changing the ratios between its spectral bands. Can that rule reproduce repeated observations of a real soil sample? We allow a separate positive brightness for **every observation**, even within the same state. This gives the rule considerable freedom. Failure would rule out that representation of the recorded numbers at a specified tolerance. It would not identify a physical cause.

Use Felix M. Riese and Sina Keller, [Hyperspectral benchmark dataset on soil moisture](https://doi.org/10.5281/zenodo.1227836), 2018. The authors’ [pinned repository](https://github.com/felixriese/hyperspectral-soilmoisture-dataset/blob/c6710683a9b0802bd2e89b6beb910a71205be428/README.md) describes the five-day Karlsruhe campaign, one bare soil sample, a moisture probe at 2 cm and camera bands. [Riese, §3.6.1](https://publikationen.bibliothek.kit.edu/1000120067/77362035#page=67) describes the stationary camera, white reference and spatial averaging. Use the [CSV](https://github.com/felixriese/hyperspectral-soilmoisture-dataset/blob/c6710683a9b0802bd2e89b6beb910a71205be428/soilmoisture_dataset.csv) from this revision under its [CC BY 4.0 notice](https://github.com/felixriese/hyperspectral-soilmoisture-dataset/blob/c6710683a9b0802bd2e89b6beb910a71205be428/LICENSE). Credit the authors and label any extracted values and calculated summaries. No source images or entire data file in this package.

Publish this design before inspecting any measurement rows. The catalog, prior descriptions, column names, byte size, line count and file digest were checked beforehand. The CSV has 1,696,782 bytes and SHA256 `ca62b37cc0c7549fdf966382cffac7b0fd701ee9b6d8cbf04f806da96dd1f42f`. Require 679 rows and the four metadata columns followed by 125 bands from 454 through 950 nm at spacing 4 nm. Parse decimals exactly. Stop on inconsistent identity, missing required data, nonfinite values, duplicate record indices or nonpositive selected band readings. Do not silently drop observations.

## Frozen comparison

Use the three recorded bands at 470, 550 and 650 nm. These are simple visible-wavelength samples, neither display RGB nor calibrated human colour. Keep all observations, including repeated times. Do not treat timestamps as interventions.

1. Give the entire sequence one common spectral shape.
2. Assign a shape to each moisture reading rounded to the nearest whole percentage point, with half points rounded upward.
3. **Primary.** Assign one shape per exact reported moisture percentage, grouping numerically equal decimals together.
4. Assign one shape per exact reported moisture and temperature pair.

Each group may choose its shape independently. For each grouping report the number of groups, nonsingleton groups, records in them and maximum occupancy. A singleton fits exactly by construction. If the primary grouping lacks repeats, mark the primary comparison uninformative. A smaller error after adding temperature can reflect finer subdivision alone.

## Decision and verification

For positive observations y at record i and band j, approximate each entry by gᵢ cⱼ, with one gain per row and one positive shape c per group. Require |gᵢ cⱼ − yᵢⱼ| ≤ δ yᵢⱼ for all entries. The primary question is whether **every** exact-moisture group admits a fit at δ = 0.05. Include equality. Also report 0.01 and 0.10. These are descriptive tolerances, with no sensor or perceptual interpretation.

This is an application of rank-one approximation. The allowed log ratio of fitted to observed value ranges from log(1−δ) to log(1+δ). Since the row gains are free, subtracting the midpoint gives a symmetric log error tolerance of ½ log R, where R = (1+δ)/(1−δ). See [Krivulin and Romanova (2018)](https://doi.org/10.3103/S106345411802005X) for log-Chebyshev rank-one approximation. The maximum over reciprocal band-ratio matrices is the setting of [Krivulin, Corollary 5](https://arxiv.org/pdf/1503.04003#page=10). We apply the existing criterion to a recorded material state.

Eliminating the gains gives cⱼ/cₖ ≥ Mⱼₖ / R, where Mⱼₖ is the maximum observed yᵢⱼ/yᵢₖ in the group. Multiply around each directed cycle. A violation occurs if a product of m maxima exceeds Rᵐ. Conversely, absent a violation, assign each band the maximum product of edge weights Mⱼₖ / R along paths ending at j, starting every band at weight one. Removing repeated vertices cannot reduce a path product. The resulting shape admits a nonempty gain interval for every row. With three bands it suffices to check three two-edge cycles and two oriented triangles.

Use exact rational comparisons. Report the number of incompatible groups and their records at each tolerance. Separate groups that fail only through a triangle. For every grouping bracket the least tolerance that fits all groups to within 10⁻⁶ absolute. Provide an attaining cycle with source indices and band ratios, resolving ties by band order and then first file row. A group of repeated observations with identical ratios has threshold zero.

Independently solve the original linear inequalities in the three shape components and reciprocal row gains at each reported tolerance and bracket endpoint. Fix one component to one. Check feasible witnesses against every original entry and certify rejected cases by exact cycle products. Test constant shape, common brightness rescaling, an equality boundary, a triangle missed by all two-edge tests, and a singleton. Stop on disagreement. Keep offline checks reproducible from compact derived records or attributed extracts, with optional verification against the pinned source.

The [implementation](shape.py) checks the cycles and independently propagates bounds between the three band variables and all reciprocal gains. A simple path between bands has at most two intermediate gain variables. Improvement after a third propagation through the rows requires a cycle whose product exceeds one. The [offline checks](test_shape.py) use invented observations only. Run `python -B soil-colour/test_shape.py` from the repository root.

The measurements come from one sample. The calculation makes no prediction on held-out samples. Unequal illumination spectra, calibration, surface moisture differing from the buried reading and measurement noise can all change the ratios. Nothing here isolates wetting from drying, estimates roughness, validates normals at individual grains or proves that a model needs weather history.

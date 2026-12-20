# How much surface relief can three fixed predictions explain?

Five successive storms have the same dose. We ask whether three fixed predictions could explain the recorded surface measurements for one texture and preparation, even if we let each observation choose the closest prediction. The [protocol](Plan.md) distinguishes this generous rule from a second test that assumes every tray was measured at each visit. It also explains why repeated spectral measurements cannot be counted as extra trays.

## Status

Only invented cases have been tested. The archive catalogue, header and rainfall schedule were available during design. The study authors' discussion of trends was already known. No result about the measured surface values is reported here.

## Reproduce the controls

From the project root run the following with Python 3.11 or later and the standard library.

```sh
python -B rainfall-memory/bounds.py
python -B rainfall-memory/test_triplets.py
python -B rainfall-memory/test_archive.py
```

* [Scalar check](bounds.py) compares sorted matching with 10,368 assignments on eight invented inputs.
* [Geometry checks](test_triplets.py) compare [three fixed predictions](triplets.py) with explicit block partitions on 924 sorted multisets. One paired example gives perfect separate fits and incompatible joint fits.
* [Archive checks](test_archive.py) exercise all 45 cells, repeated records, ordering, exact decimal differences and 17 malformed inputs.

## Input requirements

The [archive reader](archive.py) accepts the folder containing the original two CSV files `rainfall_doses.csv` and `soils_measurements.csv` from [Zenodo](https://doi.org/10.5281/zenodo.7074990). It has no network functionality. It checks the version fingerprints, validates the selected grid and prints only structural counts. No measurements are bundled. The default reproduction uses invented data only.

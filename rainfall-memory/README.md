# How much surface relief can three fixed predictions explain?

Five successive storms have the same dose. We ask whether three fixed predictions could explain the recorded surface measurements for one texture and preparation, even if we let each observation choose the closest prediction. The [protocol](Plan.md) distinguishes this generous rule from a second test that assumes every tray was measured at each visit. It also explains why repeated spectral measurements cannot be counted as extra trays.

## Status

The [first archive check](Identifiers.md) stopped at the group labels. The corrected reader passed. [Results](Results.md) give all nine groups and the limits of interpreting the measured differences. Run `python -B rainfall-memory/test_table.py` to check the displayed table against the released aggregates without downloading any data.

The [survey transfer design](Forecast.md) asks whether one earlier measurement helps predict relief after a gap. The [results](Transfer.md) show a pooled improvement but inconsistent transfer across textures. The offline checks cover [invented comparisons](test_forecast.py) and [reported aggregates](check_forecast.py).

A [synthetic visit swap](VisitOrder.md) shows why matching the static report alone cannot validate the survey order used for forecasting.

## Reproduce the controls

From the project root run the following with Python 3.11 or later and the standard library.

```sh
python -B rainfall-memory/bounds.py
python -B rainfall-memory/test_triplets.py
python -B rainfall-memory/test_archive.py
python -B rainfall-memory/test_identifiers.py
python -B rainfall-memory/test_boxes.py
python -B rainfall-memory/test_report.py
```

* [Scalar check](bounds.py) compares sorted matching with 10,368 assignments on eight invented inputs.
* [Geometry checks](test_triplets.py) compare [three fixed predictions](triplets.py) with explicit block partitions on 924 sorted multisets. One paired example gives perfect separate fits and incompatible joint fits.
* [Archive checks](test_archive.py) exercise all 45 cells, repeated records, ordering, exact decimal differences and 17 malformed inputs.
* [Identifier checks](test_identifiers.py) reproduce the failed field mapping and verify its correction without using the source measurements.
* [Matching checks](Matching.md) verify the paired optima by placing three rectangles and checking which observations can share them.
* [End-to-end checks](test_report.py) run 165 invented source rows through both priority orders. With the two versioned files available, `python -B rainfall-memory/report.py DIRECTORY` performs the [analysis](report.py) after validating the entire selected grid. Only the aggregate errors, agreement flags and structural counts are printed.

## Input requirements

The [archive reader](archive.py) accepts the folder containing the original two CSV files `rainfall_doses.csv` and `soils_measurements.csv` from [Zenodo](https://doi.org/10.5281/zenodo.7074990). It has no network functionality. It checks the version fingerprints, validates the selected grid and prints only structural counts. No measurements are bundled. The default reproduction uses invented data only.

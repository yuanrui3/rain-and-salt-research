# Paired dune scans have an unresolved horizontal offset

**The two sets of calibration notes differ by 34 mm for one wave condition.** We can test a change expressed relative to the same run's coverage if all six scans share a translation. We cannot place such a change at a known distance from the original dune toe without further checks.

## What the source says

The [public package](Directory.md) supplies a guide, a table of translations and a processing script. We read those three members as data. We did not execute the script or open any profile. Its initial and final processing branches select the same two groups. The guide and table agree with each other.

| Test numbers | Horizontal shift in guide and table | Horizontal shift in script | Processed runs with all six filenames |
|---|---:|---:|---:|
| 01–09 and 19–24 | −3628 mm | −3628 mm | 15 |
| 10–18 and 25–29 | −4128 mm | −4162 mm | 13 |

All three sources give a vertical translation of 1920 mm. The guide specifies millimetres for the two stored columns. The script labels its plots in metres, so a plot label alone is insufficient evidence for the units of the files. The script cannot establish which version produced the released values. The translations in this table are for processing raw coordinates. Do not add them to already processed profiles.

The guide assigns suffixes 1, 2 and 3 to positions 20, 45 and 70 cm across the flume. These are nominally paired line locations. Neither a repeated label nor a common translation establishes exact point correspondence or equal coverage. The [article](https://www.nature.com/articles/s41597-025-05935-4) and dataset guide locate the horizontal origin at the initial dune toe and the vertical origin at the flume floor.

## What the directory alone missed

The guide flags partial offshore coverage in the final scans of T14 and T24, initial scans of T16, T19 and T21, and both phases of T22. T26 lacks profile data. Consequently six of the 28 runs with paired names have a documented coverage limitation. The remaining 22 still need checks. The presence of a translation entry for T26 does not establish that scans were released.

A comparison at a fixed absolute location is sensitive to a horizontal shift even if it affects all six curves. In contrast, a window defined by the intersection of the six recorded horizontal extents translates with them. This observation motivates the [within-run comparison](Plan.md). It cannot repair a different offset for each line or a change of position between phases.

## Audit

Use `python dune/registration.py < "4.1 LIDAR Data - Initial and Final Beach Profiles.zip"` on the [v1 archive](https://doi.org/10.5281/zenodo.15718380) by Conti, Splinter and Turner, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The [checker](registration.py) verifies the archive and three member digests, reads the table and extracts the declared constants. We separately inspected the selection conditions at lines 64 and 127, the two vertical additions and the plotting labels. No measurement values are redistributed.

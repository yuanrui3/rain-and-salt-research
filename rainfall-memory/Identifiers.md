# First input check stopped at the soil identifiers

The [original reader](https://github.com/yuanrui3/rain-and-salt-research/blob/a40397786ff9490194ae95df0c5c58e576d56160/rainfall-memory/archive.py) rejected the first selected record at the texture and preparation check. The lengths and catalogue checksums of both source files passed. The reader checked the group key before converting either geometry field. No numerical relief result was produced.

## What the labels mean

We then inventoried only the texture, event, preparation and repetition labels in [archive version 1](https://doi.org/10.5281/zenodo.7074990). The [study methods](https://doi.org/10.1029/2022EA002642) identify three textures by both name and abbreviation. The archive stores these together. Our original parser accepted a name or an abbreviation separately. The preparation field uses digits where the [data dictionary](https://zenodo.org/records/7074990/files/metadata.pdf?download=1) uses an R prefix.

| Source texture | Analysis group | Source preparation | Analysis group |
|---|---|---|---|
| Loam (L) | L | 1 | R1 |
| Loamy sand (LS) | LS | 2 | R2 |
| Sandy loam (SL) | SL | 3 | R3 |

The two mappings are independent. All nine combinations remain required. Each preparation is a separate group. A consistent permutation of preparation names would only rename the results. We make no inference from their ordering. Event numbers span 0 through 8. Repetition labels are 1 through 4 in one field and a through c in the other. The dictionary does not establish a persistent tray identity from either field.

## Amendment before another attempt

Use the [version 1 mode](archive.py) for the exact six strings above, with no fallback to the original parser. Retain the original event filter, pair deduplication, physical range, grid coverage, number of pairs per cell and failure rules. Retain the same scalar and two-channel calculations and all limits on interpretation in the [plan](Plan.md). Publish the correction and [synthetic regression tests](test_identifiers.py) before a second attempt. If another structural check fails, stop again and report the check before changing anything.

The synthetic test builds 45 unique mock values. It verifies that the planned labels and the corresponding file spellings give the same grid and exact values in their respective modes. It also reproduces the original rejection, rejects mixed labels, and checks that missing cells, impossible or missing measurements and a fourth distinct pair still stop the analysis.

Run `python -B rainfall-memory/test_identifiers.py` from the repository root without any external files. With both unmodified source CSV files in a separate directory, `python -B rainfall-memory/archive.py DIRECTORY --original` reproduces the rejected spelling. The default command uses version 1.

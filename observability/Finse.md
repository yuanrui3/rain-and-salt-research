# How many camera triplets can we verify at Finse?

**The released 2018 camera folders allow at most 31 distinct three-camera sets without reusing an image.** We cannot reproduce a 34-date series from those folders alone. The filenames do not establish even 31 synchronized dates.

[Filhol et al., section 3](https://doi.org/10.1029/2018WR024530) describe selecting 34 midday sets between 10 May and 12 June 2018. The [Zenodo release](https://zenodo.org/records/1745680) describes 10 May through 10 June. Inclusive, those periods span 34 and 32 days. Neither description establishes which dates a particular camera file represents.

| 2018 camera | JPEG entries |
|---|---:|
| East | 31 |
| Middle | 32 |
| West | 32 |

Each complete set consumes one image per camera. The smallest count therefore limits the number of sets, even before imposing synchronization. All 95 names are numeric camera identifiers without explicit dates. Never align these streams just by their sorted positions. A missing capture could shift every later pairing. Three additional JPEGs are in a folder labelled 2017 and cannot fill a 2018 gap.

This is a limit on this release for our proposed check. It says nothing about how many images the original authors had. We inspected no image, GPS record or archived program. The filenames also leave the role of each ground control point unresolved. Before evaluating registration, separate points used to align the cameras from those used to check them, and verify exposure times against a common clock. A camera triplet alone cannot provide independent normal or roughness labels.

## Reproduce the count

The file `data_archive.zip` has 648,726,109 bytes. We read the final 22 bytes to locate its 13,261-byte central directory. Two parsers agreed on all 116 entries. SHA-256 of the directory followed by the footer is `1926f57c21ecef99c8cd95d03e4d2002bdba01991b6478591b3cb4ce3966d409`. This identifies the inventory, not the member contents.

From the repository root run `python -B observability/finse.py` for invented controls. With a local copy of the cited release or its final 13,283 bytes, run `python -B observability/finse.py data_archive.zip`. The [checker](finse.py) reads only that suffix and validates its digest before counting. It makes no network request. The public CPU suite runs only the synthetic controls.

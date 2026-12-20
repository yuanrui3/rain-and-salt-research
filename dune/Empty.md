# Two named profiles contain no observations

The first schema check under the [published protocol](https://github.com/yuanrui3/rain-and-salt-research/blob/29870edf906496d547955287acbb3111f603dffa/dune/Plan.md) stopped at the third initial profile of T05. The file was empty. We computed no change scores. The check had parsed earlier records and did not report elevation values or ranges.

A separate directory audit of the same [v1 archive](Directory.md) found two zero-byte processed members. Both correspond to line 3 of T05, one initial and one final. Of 168 processed entries, 166 have nonzero size. These entries range from 11,948 to 18,997 bytes. Nonzero size cannot establish valid coordinates.

The [original inventory](Directory.md) counted names. It correctly found 28 runs with all six names, including T05. Only 27 have six nonempty entries. T26 still has no processed names. The [six runs flagged for partial coverage](Registration.md) are distinct from those two cases.

## Amendment before scoring

Keep the original [plan](Plan.md) and its strict parser available. Only for a new, separately labelled replay of the exact pinned source, classify T05 as structurally unavailable for the three-line comparison. Require both named line-3 entries to have zero size and no other processed entry to be empty. Preserve T05 in the inventory and withhold its scores at every resolution. Do not substitute raw scans, drop the third line or score just the two surviving lines. Keep the six documented partial runs separate from the remaining 21 candidate runs.

Repeat the full schema check for every nonempty profile, including the four surviving T05 profiles. Report any further failure and stop before scoring. All other coverage rules, thresholds, geometry checks, normalization and controls remain unchanged. Publish this amendment and its tests before trying the amended replay. A missing measurement is not evidence for zero erosion.

## Checks and optional source replay

Run `python dune/test_empty.py` and `python dune/test_amended.py` with assertions enabled. Invented fixtures check 504 inventory changes and compare the output for every unaffected run at all three resolutions against the original reader. The tests also reject malformed surviving records.

For the directory check use `python dune/empty.py < profiles.zip` with archive 4.1 from [Conti, Splinter and Turner, Zenodo v1](https://doi.org/10.5281/zenodo.15718380), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The size counts above are derived from its ZIP directory. No profiles are redistributed.

Only after the [eligibility checks](Plan.md) pass, use `python dune/amended.py --source < profiles.zip` to reproduce the amended report. The reader verifies the pinned digest and directory before parsing. It cannot resolve units or sentinel conventions automatically. In the T05 count row, zeros in positions three and six denote zero records. Retained coverage is unavailable. T26 has no count data. Neither has a score row.

# Can a flume test check a history-dependent dune update?

This is a directory audit before any profile values. Inspect the public file inventory and only the central directory of the initial/final profile archive. Do not open any entry or score a treatment. The question is whether names alone provide candidate before/after scans with matched cross-flume labels for the 29 declared tests. Check each test separately for missing or duplicate labels and unclassified names. Retain the original archive digest.

[Conti, Splinter and Turner, Table 4](https://www.nature.com/articles/s41597-025-05935-4#Tab4) describe 18 combinations of two wave conditions, three water levels and three starting moisture categories over 4,000 waves. Nine runs use previously represented settings for 8,000 waves. The remaining two runs use rising water with wave condition B and minimum starting moisture over 4,000 waves. These are runs in one facility. A second duration changes exposure. It cannot test subdivision of an unchanged physical history. The two rising runs do not by themselves establish matched initial profiles, forcing totals or final conditions.

Use only [Zenodo 15718380](https://doi.org/10.5281/zenodo.15718380), v1, CC BY 4.0, archive 4.1. Instrument coordinates use the initial dune toe and flume floor as references. Report matched names as metadata only. Actual spatial registration, sampling, calibration, common observation support and channel limits require independent checks before a comparison. No video, wave record or raw scan access is needed for this inventory.

## What the archive contains

**The processed directory lists complete start and end names for 28 of the 29 runs.** All six expected T26 names are absent from that directory. This observation concerns filenames only. It does not establish whether the run took place or whether measurements exist elsewhere.

We read the central directory of `4.1 LIDAR Data - Initial and Final Beach Profiles.zip` in memory. Its 337 file paths were distinct. In the processed folder, all 168 names matched a test identifier, initial or final phase and one of three numbered lines. There were no duplicate combinations. Thus 18 standard, eight extended and two rising-water tests have complete names. The 84 line pairs are nested in 28 runs. Treating them as 84 independent interventions would overstate replication.

This inventory supports a future test of whether one line represents the change across a small beach section. It does not yet establish that equally numbered lines revisit the same physical section. A surface height profile alone cannot provide a target optical roughness, a rendered normal or evidence about the lifetime of a footprint. The two rising tests are candidates for studying the history of forcing, subject to verifying a common coordinate frame and comparable wave inputs.

## Reproduction and credit

Source metadata from Stefano Conti, Kristen D. Splinter and Ian Turner (2025), [dataset v1](https://doi.org/10.5281/zenodo.15718380), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We derived the inventory from filenames. No optical or elevation values were read. The ZIP contains 3,571,953 bytes. Its SHA-256 digest is `17d0d91a37798d011c9260e320167556590be8cecb9b8b508687e88a0fbd4aa4`.

Run `python dune/test_directory.py` for invented omissions and a check of the [recorded counts](inventory.txt). This offline test cannot verify the source itself. To reproduce the directory read with the original local archive use

```sh
python dune/directory.py < "4.1 LIDAR Data - Initial and Final Beach Profiles.zip" | cmp - dune/inventory.txt
```

The [reader](directory.py) checks size and digest and does not extract or open members.

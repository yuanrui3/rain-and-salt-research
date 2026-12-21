# How many missing readings erase the warming flag’s advantage?

At the common allowance of 0.02, 322 of 334 single omissions preserved the original temperature-only limit. **None of those 322 erased the advantage of the warming flag.** With more omissions, three records lost the advantage after removing a block of 8, 8 or 18 readings respectively. In the other three, no permitted deletion pattern could erase it while preserving the original limit.

The [full-record comparison](TrendResults.md) asked how steep a reflectance curve against temperature had to be to match all recorded intervals. A separate curve for recent warming could reduce this requirement. We now test whether losing observations can erase the entire reduction, while retaining a pair of readings that forced the original temperature-only limit.

## Delete one intermediate reading

Keep the first observation as context and the final reading as an endpoint. Recompute the warming flag from each retained observation's new predecessor. As a control, give the same retained observations their full-record flags. The saved flags can depend on omitted readings. They isolate the effect of changing the predecessor.

The first three count columns after the file name give the number of possible single deletions, the number that leave the original temperature-only limit unchanged, and the number that also reach that limit with recomputed flags. The next column gives the corresponding count with saved flags. Counts are not event frequencies.

| File | Single omissions | Keep original limit | Reach it with updated flag | With saved flag | Minimum omissions | One minimum witness |
|---|---:|---:|---:|---:|---|---|
| CR_16.txt | 50 | 48 | 0 | 0 | 8 | 2,3,4,5,6,7,8,9 |
| CR_5.txt | 50 | 48 | 0 | 0 | unreachable | — |
| mars_cold_16.txt | 61 | 59 | 0 | 0 | unreachable | — |
| mars_cold_5.txt | 61 | 59 | 0 | 0 | 8 | 5,6,7,8,9,10,11,12 |
| mars_hot_16.txt | 56 | 54 | 0 | 0 | unreachable | — |
| mars_hot_5.txt | 56 | 54 | 0 | 0 | 18 | 3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20 |

## Earlier file-specific allowances

| File | Single omissions | Keep original limit | Reach it with updated flag | With saved flag | Minimum omissions | One minimum witness |
|---|---:|---:|---:|---:|---|---|
| CR_16.txt | 50 | 48 | 0 | 0 | unreachable | — |
| CR_5.txt | 50 | 48 | 0 | 0 | unreachable | — |
| mars_cold_16.txt | 61 | 59 | 0 | 0 | unreachable | — |
| mars_cold_5.txt | 61 | 59 | 0 | 0 | 8 | 5,6,7,8,9,10,11,12 |
| mars_hot_16.txt | 56 | 54 | 53 | 54 | already tied | — |
| mars_hot_5.txt | 56 | 54 | 0 | 0 | 18 | 3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20 |

Of the five records with a strict advantage at these allowances, none lost it under a single omission that preserved the original limit. Two admitted longer blocks. CR_16.txt no longer did. The sixth record, mars_hot_16.txt, started with an infinite tie. Of the 54 omissions that preserved its temperature-only incompatibility, 53 retained the incompatibility after updating the flag and all 54 retained it with saved flags. These 53 cases had no initial advantage to lose.

## Minimum omissions

The last two columns allow any subset of intermediate readings to disappear. The witness lists omitted visit indices starting from zero for the initial context. For the binary flag, a [minimum successful set](SkipLemma.md) must be a single consecutive block if there was initially an improvement. This follows from the definition of success and does not indicate clustering in real missing data. Visit counts are not elapsed times.

Deleting observations can change a model's required slope even when nothing in the underlying surface changes. These are within-file compatibility tests. They do not measure forecast errors or show that a simulator can reconstruct missing weather.

## Verification

The [protocol](SkipPlan.md) was published before measuring these omissions. For each single deletion we recomputed the exact limits and checked them against the original limiting pairs. For multiple deletions, predecessor enumeration, a shortest path through retained visits and a separate block scan had to agree. We also checked every selected witness by direct replay. A [second replay](skip_audit.py) reads the named columns into scaled integers. It finds all limiting pairs, checks which immediate predecessors can change a flag and takes the union over surviving pairs. It also checks the closest qualifying predecessor for each limiting visit.

The [archive](skip.txt) includes run counts and the longest run. To verify from the original files, set SOURCE to the directory containing the [six pinned files](inputs.txt). From the repository root run the following.

```sh
python -B frost-line/skip.py "$SOURCE" | cmp - frost-line/skip.txt
python -B frost-line/skip_audit.py "$SOURCE"
python -B frost-line/test_skip.py
python -B frost-line/test_skip_audit.py
python -B frost-line/test_skip_table.py
```

Derived omission counts and index witnesses from S. Spadaccia, L. Patty, N. Thomas and A. Pommerol, [Zenodo 7681502, version 1](https://doi.org/10.5281/zenodo.7681502), 2023, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). No raw observations are reproduced.

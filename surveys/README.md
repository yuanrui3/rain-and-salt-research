# How many independent sites does a rainfall table describe?

**Only 34 of 80,730 ways to hold out five survey dates avoid sharing a printed coordinate between the two sets.** The counts describe a hypothetical row split of a published table. We have neither split field observations nor measured a model on these plots.

[Scope and calculation](Plan.md) · [Exact counts for every size](results.txt) · [Source and counting checks](check.py)

## What was counted

[Epple, Grothum, Bienert and Eltner (2026), §2.3](https://essd.copernicus.org/articles/18/1275/2026/essd-18-1275-2026.html) describe 13 rainfall simulations in 2020 and six in 2021. We read the journal's [Table 2 workbook](https://essd.copernicus.org/articles/18/1275/2026/essd-18-1275-2026-t02.xlsx) with two readers. Its first sheet lists these dates and locations in aggregate.

| Year | Distinct dates | Distinct printed coordinate pairs | Simulations described in §2.3 |
|---|---:|---:|---:|
| 2020 | 21 | 8 | 13 |
| 2021 | 6 | 3 | 6 |

A dated row need not represent a complete usable simulation. We cannot assign the eight additional 2020 dates to runs or exclusions from this table alone. The 2021 measurements cover three positions on one monitored slope. Even different coordinates may therefore share a physical history.

Among the 11 coordinate pairs, one occurs once, six occur twice, three occur three times and one occurs five times. For a group of size m, a subset that keeps it intact can take either zero rows or all m rows. The coefficient of x^k in the product of (1 + x^m) over groups counts the subsets of size k that meet this condition. Subtracting that count from the number of all subsets gives the number sharing a coordinate. The smallest such fraction over nontrivial subset sizes was 26/27, for a single row or its complement. The five-row fraction was 80,696/80,730 (99.958%). A second calculation counts partially selected groups directly. We also enumerated every five-row subset.

The printed coordinates have finite precision. A match alone cannot establish overlapping footprints, and a mismatch cannot establish independence. No claim about the source authors' evaluation procedure follows.

## Conditions for using the archive

The [article, §§2–5](https://doi.org/10.5194/essd-18-1275-2026) describes synchronised cameras, ground control, point clouds, precision estimates and distances relative to the initial survey. The [archive metadata](https://api.datacite.org/dois/10.25532/opara-1038) lists [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We did not inspect field files or redistribute the spreadsheet.

* Establish the date-to-run mapping from the [archive](https://doi.org/10.25532/OPARA-1038). Require actual start and end times for rain and added inflow. A parenthesis in §2.3 reverses the A and B labels relative to the experiment description and Figure 5 caption. September and October 2020 also used a different sequence. Do not infer forcing from a letter or a nominal camera cadence.
* Assign connected plots, repeated runs, shared reference surveys and weather episodes to the same group before training. Keep the later run following the break with the earlier run. A changed initial condition prevents interpreting them as matched action branches.
* Evaluate displacement at registered locations with a known reference frame and locally resolved change. The common initial scan induces shared uncertainty. A difference along a surface normal need not equal vertical height loss. Settling, compaction and erosion can all change height.
* The proposed field outcome is physical surface change. Reconstructed slopes describe geometry. A neural correction to shading normals and optical roughness still needs separate material references and calibrated lighting. No collision, contact release or counterfactual replay follows from a rainfall sequence.

## Reproduce

Run `python -B surveys/check.py` with assertions enabled to reproduce all allocations from aggregate group sizes. The full CPU runner checks the report without network access. To check the source as well, download the linked Table 2 workbook separately and run `python -B surveys/check.py TABLE.xlsx` with its local filename. The optional reader checks the exact file hash before parsing the worksheet XML. A changed edition requires a new review.

We derived the counts from L. Epple, O. Grothum, A. Bienert and A. Eltner, [Soil surface change data of high spatio-temporal resolution from the plot to the catchment scale](https://doi.org/10.5194/essd-18-1275-2026), Earth System Science Data 18, 1275–1286 (2026), Table 2, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We grouped the entries and calculated allocation counts.

# Can survey dates stand in for independent field sites?

## Scope

This is an exploratory metadata audit. We inspected the dates and repeated coordinates in [Table 2](https://essd.copernicus.org/articles/18/1275/2026/essd-18-1275-2026-t02.xlsx) of [Epple et al. (2026)](https://doi.org/10.5194/essd-18-1275-2026) before choosing the diagnostic. No weather splits or physical outcomes are generated. The following choices precede computing the overlap counts.

Use the first worksheet only. Count each dated row once. Group exact coordinate pairs at the printed precision. Report the number of dates by year and the group size histogram. Compare dates with the number of rainfall simulations described in §2.3 without assuming a one-to-one relationship. Check the workbook independently using worksheet XML and an ordinary spreadsheet reader. If the rows cannot be reconciled between readers, stop.

## Calculation and controls

For every nonempty proper subset size k, consider a uniform draw of k dated rows without replacement. Count how many such subsets would share at least one coordinate with the complement. Divide by the total number of subsets for that k. Report the minimum across all sizes and the five-row illustration, approximately one fifth of the table. This is a hypothetical allocation rule, not a proposed split of field data.

Compute exact counts by selecting either an entire coordinate group or none of it. Verify by separately allowing partial groups with their binomial multiplicities and a flag for whether a group was divided. Check symmetry under exchanging sides, all-distinct coordinates, a single repeated coordinate, and explicit enumeration of small examples. Preserve zero counts.

## Decision before any transfer

A split with a repeated coordinate on both sides cannot establish independence by location. Absence of an exact coordinate match is insufficient to certify independence. Reconcile dates with the archive's experiment identifiers, physical plot boundaries, acquisition clocks, common slopes, storms and reference scans. Keep all connected observations together. If this leaves too few independent groups, report a descriptive case study. Do not interpret the overlap probability as a model error, measured leakage or evidence of physical overlap.

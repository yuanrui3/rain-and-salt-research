# Why a finer grid can make a disagreement disappear

A terrain designer might split each cross-shore bin in two to see whether the three surveyed lines agree more closely. On the [same recorded strip](Plan.md), narrowing a bin reduces the freedom to choose an elevation. Can this make the required adjustment smaller?

## A check on nested grids

Every supported child has a supported parent. For each line, the initial and final ranges in the child are subsets of those in the parent. Their interval of possible changes can only shrink. The same change and endpoint adjustments that work in a child also work in its parent. Both use the same initial relief. **At any supported child the minimum relative adjustment cannot be smaller than at its parent.**

Suppose the coarse grid has C supported bins, P of which need positive adjustment. Let F be the number of supported children over the whole grid.

- At most 2(C − P) children can need zero adjustment. They must descend from the compatible parents.
- If F > 2(C − 1), every supported parent has at least one supported child. The maximum over supported bins then cannot fall.
- If F = 2(C − 1), a parent attaining the maximum may lose both children. Its conflict may disappear from the report even if every coordinate is unchanged.

This is a consistency check on the same horizontal extent, edge convention and vertical normalization. It does not relate non-nested grids, measurements at different times or different runs.

## A sharp example

Take a horizontal interval from 0 to 64 and compare 32 with 64 bins. For all six profiles the points at 0 and 1 are at height 0 and those at 62 and 64 have height 100. The remaining samples are at 2, 3 or both. Their heights are zero except on the final visit to line 1, where they are 4. Within [2,4) the three changes are 4, 0 and 0. The minimum per-endpoint adjustment is 1, exactly 1% of initial relief. The strict 1% exclusion criterion is therefore false.

All three occupied parents have support. Four fine bins at the ends always have support. If one profile uses 2 only and another uses 3 only, neither child of [2,4) has all six profiles. The maximum drops from 1% to zero. Give every profile a point at 2 and that 1% conflict reappears.

There are 3⁶ = 729 assignments in this construction. Each child can have all six records in 2⁶ assignments. Both do so in just one assignment. Thus 602 patterns lose both children, 126 retain one and one retains both. These counts describe an enumeration, with no sampling probabilities or measured failure rates.

Run `python dune/test_summary.py` with assertions enabled. It checks all 729 assignments and exercises the [report reader](summary.py) at exact cutoffs, with missing coverage and with deliberately corrupted summaries. In its aggregate output, unscored slots count all bin positions without a reported bound, including any run lacking a usable reference relief. The two structurally unavailable runs are listed separately in the inventory.

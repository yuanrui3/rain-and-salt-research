# How many boundary shifts account for a small failure set?

At 48 bits, the fully rounded table fails on less than 0.000000000020 of the unit heat range. **At least 10,609 of the 27,216 internal boundaries** contribute to that set. Each contributes over a positive length. This follows from the published [failure lengths](Results.md) and grid spacing. It does not require identifying individual records or repeating the search.

## Two controlled comparisons

Hold the representatives fixed while rounding the record boundaries. The first comparison uses the original representatives, the second uses the already rounded representatives. Each entry below is a lower bound on the number of boundary intervals intersecting newly failing heats in positive length. The same boundary can count in both columns.

| Bits | Ideal to Edges | Heats to Both |
|---:|---:|---:|
| 16 | 11,661 | 7,379 |
| 24 | 10,578 | 10,502 |
| 32 | 10,676 | 10,675 |
| 48 | 10,609 | 10,609 |

## Derivation

A record owns its right endpoint. For heat h the record number is the number of internal boundaries strictly below h. Moving a boundary from a to b changes this comparison exactly on (min(a,b), max(a,b)]. At zero no comparison changes. Because both lists are ordered, the comparisons that are true always form a prefix. The selected record therefore changes on exactly the union of these intervals, even with ties.

Let F and G be the failing sets before and after boundary rounding. Failure means more than two mismatched observations in at least one forecast. At an unchanged record, all three reconstructions are unchanged. Thus the length of G outside F is bounded by the length of the union of boundary intervals. This argument counts a heat once even if several forecasts fail.

Let D be the reported lower length of G minus the reported upper length of F. Newly failing length is at least D, since some previous failures might disappear. On a grid with M = 2ᵖ − 1 steps, each boundary moves at most 1/(2M). If k intervals intersect the newly failing set in positive length, their total length is at most k/(2M). Consequently k is at least the ceiling of 2MD for the positive D in these comparisons.

At 48 bits the original table and the table with rounded representatives alone both pass everywhere. The lower length after moving boundaries is 0.000000000018844 in both comparisons. Multiplication by twice the grid size puts the result strictly between 10,608 and 10,609. No records are empty at this precision. The rounded boundaries are distinct, so their movement intervals occupy separate nearest-grid cells up to endpoints. Each counted interval therefore identifies a distinct record transition. At lower precision, coincident rounded boundaries can make intervals overlap and prevent unique attribution.

The count is a post hoc geometric consequence for this fixed construction. It does not measure failure frequency in play, give a minimum precision for all tables or establish a visual difference. A singleton can still break a worst-case guarantee without contributing any length.

Run `python finite-save/edge_count.py` to check the table and `python finite-save/test_edge_count.py` for synthetic half-step, stationary and duplicate boundaries.

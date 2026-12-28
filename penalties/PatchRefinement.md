# Equal bit widths can hide incompatible material labels

An exact label groups starting states with the same entire byte sequence. A label built for the reference material alone loses some joint normal and roughness distinctions needed by the learned material in nine of the 26 swept families. In the reverse direction eight families lose distinctions. Yet a newly designed label supporting both materials costs **no extra fixed-width bits** over either joint label within any family.

The experiment uses the [original grid](PatchNormal.md) and [rational sweep](PatchFill.md) at phase 100. A query covers 184 minutes and 16 centres. A normal contributes three component bytes. A joint query includes these and the roughness byte. All costs assume that the decoder knows the family and can use a free table.

| Sample | Channel | Max reference | Max neural | Max paired | More than reference | More than neural | Extra bits over reference | Extra bits over neural |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| grid | rough | 6351 | 6354 | 6355 | 8 | 6 | 0 | 0 |
| grid | normal | 2520 | 2766 | 3890 | 21 | 21 | 13 | 6 |
| grid | joint | 6351 | 6354 | 6355 | 8 | 6 | 0 | 0 |
| sweep | rough | 7539 | 7546 | 7547 | 9 | 8 | 0 | 0 |
| sweep | normal | 2655 | 3009 | 4313 | 21 | 21 | 15 | 10 |
| sweep | joint | 7539 | 7546 | 7547 | 9 | 8 | 0 | 0 |

The last four columns count families. Maxima are taken separately. Normal-only labels show a different cost. On the sweep, supporting both normal sequences took more bits in 15 families relative to reference and ten relative to neural.

## Recoverability

A paired label records the two sequence identities together. Projecting onto either identity is surjective. The single identity determines the pair exactly when both sets have the same size. If the paired count is larger, at least one old identity must split. Spare codewords can accommodate these splits in a new encoding. An existing save that discarded the distinction cannot reconstruct it from the old identity alone. If the old joint identity must stay intact, [one extra bit saved at encoding](PatchSuffix.md) suffices in the worst case here.

In family 3 the reference joint label ties sweep rows 1296 and 1297 while the neural label separates them. The neural joint label ties rows 1430 and 1431 while the reference separates them. Rows are zero based in increasing rime order, starting at the lower endpoint and advancing once per distinct crossing.

A [direct byte comparison](refinement_witness_check.py) located the [only differing output](refinement-witness-check.txt) for each of those pairs. At minute 38 the first pair changes neural roughness at centre 5 from 28 to 29. At minute 31 the second changes analytic roughness at centre 12 from 26 to 27. Centres are zero based. A one-level discrepancy suffices to disprove exact recovery even when its visibility is unknown.

[Plan](PatchRefinementPlan.md) · [Per-family counts and first ties](patch-refinement.txt) · [Grouping by full signatures](patch_refinement.py) · [Scalar check](test_patch_refinement.py). The check verifies component monotonicity over each minute's attained range before counting changes. The findings concern reusing sequence identities across two synthetic materials. They do not compare image quality or measure storage in the game.

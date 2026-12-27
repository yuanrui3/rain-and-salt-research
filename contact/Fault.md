# One missing site can hide the difference between two histories

Seven sites [suffice without errors](Panel.md) to distinguish all 33 common past displacements immediately using eight-bit neural roughness. **Even all 16 sites fail if one site can be missing.** At displacements −6 and −4, only site 13 differs. Its signed difference changes from zero to one. Removing that position leaves identical answers.

The question changes if each site can answer every allowed future query. At horizon one, each site provides three answers, for a step down, a wait and a step up. Six sites then suffice to tolerate a known erasure. Eight suffice to correct one unknown substitution. This assumes the entire response is available. Observing just one actual next step would give less information.

## What counts as a fault?

In this [follow-up](FaultPlan.md) each site supplies a vector of signed differences at all allowed displacements. The goal is to preserve every distinction in the 16-site responses. If two past displacements already agree everywhere, we leave them merged. In particular, a repeated base table is robust to losing sites despite distinguishing few displacements.

The distance between two unequal responses is the number of sites where their vectors differ. Distance at least two prevents a single known erasure from hiding any distinction. Distance at least three permits correction of one arbitrary substitution by choosing the only response within one site of the received vector. At distance two, changing one of the two differing sites can give a vector one substitution away from either original. At distance one, one response can become the other directly.

## Minimum panels

Each fault column lists the minimum number of sites, the number of panels of that size and the first panel in index order. A dash means even the full panel fails. The witness columns give the minimum positive distance over the full panel and one pair of past displacements attaining it. Site indices start at zero.

| Table | Bits | Horizon | Distance | Witness | One erasure | One substitution |
|---|---:|---:|---:|---|---|---|
| neural | 8 | 0 | 1 | (-6, -4) | – | – |
| neural | 8 | 1 | 4 | (-7, -5) | 6 / 10 / 0, 1, 4, 7, 11, 13 | 8 / 7 / 0, 1, 4, 5, 8, 10, 11, 13 |
| neural | 8 | 4 | 8 | (-4, 9) | 4 / 211 / 0, 1, 2, 4 | 5 / 30 / 0, 1, 4, 5, 7 |
| neural | 8 | 5 | 10 | (-15, -9) | 3 / 2 / 1, 4, 13 | 5 / 357 / 0, 1, 2, 4, 9 |
| neural | 8 | 16 | 14 | (-16, -14) | 2 / 10 / 0, 2 | 3 / 10 / 0, 2, 9 |
| neural | 12 | 0 | 2 | (-14, -9) | 12 / 1 / 0, 2, 3, 4, 5, 6, 8, 9, 10, 11, 14, 15 | – |
| neural | 12 | 1 | 5 | (-9, -5) | 5 / 6 / 2, 3, 6, 10, 14 | 7 / 8 / 1, 2, 3, 6, 9, 10, 14 |
| neural | 12 | 4 | 11 | (-7, 13) | 3 / 111 / 0, 1, 2 | 4 / 88 / 0, 1, 2, 12 |
| neural | 12 | 5 | 13 | (-14, -11) | 2 / 6 / 2, 10 | 3 / 4 / 2, 10, 13 |
| neural | 12 | 16 | 15 | (-9, 14) | 2 / 105 / 0, 1 | 3 / 455 / 0, 1, 2 |
| analytic | 8 | 0 | 1 | (-15, -13) | – | – |
| analytic | 8 | 1 | 3 | (7, 9) | 6 / 15 / 0, 1, 4, 5, 7, 11 | 8 / 4 / 0, 1, 4, 5, 7, 8, 9, 11 |
| analytic | 8 | 4 | 10 | (-16, 3) | 4 / 306 / 0, 1, 2, 4 | 5 / 81 / 0, 1, 2, 4, 8 |
| analytic | 8 | 5 | 10 | (-15, 4) | 3 / 4 / 0, 11, 14 | 5 / 664 / 0, 1, 2, 3, 4 |
| analytic | 8 | 16 | 14 | (-14, -5) | 2 / 15 / 0, 3 | 3 / 20 / 0, 3, 10 |
| analytic | 12 | 0 | 1 | (-10, -5) | – | – |
| analytic | 12 | 1 | 5 | (-11, -3) | 5 / 1 / 2, 3, 5, 11, 14 | 8 / 103 / 0, 2, 3, 5, 8, 11, 12, 15 |
| analytic | 12 | 4 | 11 | (-14, -11) | 2 / 1 / 2, 14 | 4 / 69 / 0, 2, 11, 14 |
| analytic | 12 | 5 | 12 | (-15, -12) | 2 / 1 / 2, 14 | 4 / 363 / 0, 2, 3, 10 |
| analytic | 12 | 16 | 14 | (9, 15) | 2 / 66 / 0, 2 | 3 / 220 / 0, 2, 3 |
| base | 8 | 0 | 16 | (-16, -14) | 2 / 120 / 0, 1 | 3 / 560 / 0, 1, 2 |
| base | 8 | 1 | 16 | (-16, -15) | 2 / 120 / 0, 1 | 3 / 560 / 0, 1, 2 |
| base | 8 | 4 | 16 | (-16, -15) | 2 / 120 / 0, 1 | 3 / 560 / 0, 1, 2 |
| base | 8 | 5 | 16 | (-16, -15) | 2 / 120 / 0, 1 | 3 / 560 / 0, 1, 2 |
| base | 8 | 16 | 16 | (-16, -15) | 2 / 120 / 0, 1 | 3 / 560 / 0, 1, 2 |
| base | 12 | 0 | 16 | (-16, -14) | 2 / 120 / 0, 1 | 3 / 560 / 0, 1, 2 |
| base | 12 | 1 | 16 | (-16, -15) | 2 / 120 / 0, 1 | 3 / 560 / 0, 1, 2 |
| base | 12 | 4 | 16 | (-16, -15) | 2 / 120 / 0, 1 | 3 / 560 / 0, 1, 2 |
| base | 12 | 5 | 16 | (-16, -15) | 2 / 120 / 0, 1 | 3 / 560 / 0, 1, 2 |
| base | 12 | 16 | 16 | (-16, -15) | 2 / 120 / 0, 1 | 3 / 560 / 0, 1, 2 |

## Rounding and verification

The smallest distance to an output rounding boundary across all 24,576 roughness evaluations was about 6.32 × 10⁻⁸ in normalized roughness, in the twelve-bit analytic case. A perturbation of at most 10⁻¹² to each computed scalar leaves every rounded table unchanged. Losing a site is a different failure from perturbing the arithmetic.

The [first calculation](panel_fault.py) records which sites distinguish each pair, then searches subsets in order of size. The [second](test_panel_fault.py) starts with the sets of sites on which unequal responses agree. All subsets of each such set fail even without faults. Adding one or two sites to these failing sets gives the complete failure sets for a known erasure or unknown substitution, respectively. We also delete one or two sites from the selected panels and check that the projected class counts survive. Run `python -B contact/test_panel_fault.py`.

These tests assume one common displacement and a known table at each site. They give no frequency estimate for occlusions or measurement errors.

The [single trajectory test](OnePath.md) asks how much motion is required when only one path can be observed.

# What can saved roughness values tell us about the original error?

Keeping the reference at full precision made one simple comparison worse. On an existing synthetic patch, the lookup table gave 159 wrong decisions when we stored both values in eight bits and compared the decoded numbers. Storing just the prediction in eight bits and keeping the reference exact gave **2,952** wrong decisions. But the full reference also let us certify three failures where storing both values could certify none.

The comparison asks whether absolute roughness error exceeds 1/4096. This is a numerical probe borrowed from the clear material fixture. It is much smaller than one eight-bit code interval. Two similar values often round to the same code, hiding their individual rounding errors in the subtraction. Replacing one rounded value with its original breaks that cancellation. Retaining the exact reference still allows a reader to reproduce the two-code rule by rounding it again.

## A comparison that can defer

The [plan](PatchDecisionPlan.md) uses the same 16 registered positions and 218 frost codes for both methods. At each position and code the source decision compares the two binary64 outputs as exact numbers. We round to the nearest unsigned normalized integer with ties to even. The ordinary test compares the decoded numbers. A false alarm flags a source pass. A miss accepts a source failure.

For a second test, replace each rounded value by the closed interval of half a code on either side of its decoded center, clipped to [0,1]. Keep an exact reference as a single point. Over those two intervals the largest absolute error occurs at opposite endpoints. The smallest is zero for overlapping intervals and the distance between the nearest endpoints otherwise. Certify a pass when the maximum is at most the tolerance, a failure when the minimum exceeds it, and defer otherwise. Including both endpoints at a rounding tie can be conservative.

## All 3,488 comparisons per row

The bit depth applies to the prediction. The reference uses the same depth or stays exact. The last column counts source passes among deferred comparisons.

| Method | Bits | Reference | Source passes | False alarms | Misses | Certified passes | Certified failures | Deferred | Deferred passes |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| Network | 8 | Rounded | 1864 | 58 | 1348 | 0 | 0 | 3488 | 1864 |
| Network | 8 | Exact | 1864 | 1625 | 187 | 0 | 184 | 3304 | 1864 |
| Network | 16 | Rounded | 1864 | 38 | 0 | 1732 | 1592 | 164 | 132 |
| Network | 16 | Exact | 1864 | 8 | 11 | 1826 | 1592 | 70 | 38 |
| Lookup | 8 | Rounded | 3349 | 29 | 130 | 0 | 0 | 3488 | 3349 |
| Lookup | 8 | Exact | 3349 | 2937 | 15 | 0 | 3 | 3485 | 3349 |
| Lookup | 16 | Rounded | 3349 | 13 | 0 | 3295 | 130 | 63 | 54 |
| Lookup | 16 | Exact | 3349 | 2 | 1 | 3336 | 130 | 22 | 13 |

No certificate was wrong in any row. At frost code zero all 16 sites passed both the source and decoded tests in every row. The interval rule deferred all 16 at eight bits and certified all 16 at sixteen bits. These positions recur in every arm. The counts cannot establish perceptibility, prediction quality on unseen weather or the frequency of errors on real materials.

Run `python -B intervention/patch_certificate.py` and `python -B intervention/test_patch_certificate.py`. Both reuse the existing patch constructors. The [first calculation](patch_certificate.py) uses rational arithmetic. The [check](test_patch_certificate.py) places all endpoints on a shared integer lattice and compares the decisions at every site. Independence here concerns the arithmetic applied after generating the patch.

## A stored code can change without changing a decision

After the census, we [checked sensitivity](StabilityPlan.md) to changing each computed roughness independently by up to 10⁻¹⁰. That is the tolerance used to compare two constructor implementations. This conditional check does not establish a universal platform error bound.

In the original run, one lookup prediction at frost code 186, site index 13 (starting at zero), was about 5.83 × 10⁻¹¹ from a UNORM16 rounding boundary. A permitted perturbation changed its code from 30,886 to 30,885. All reported decisions survived, including that example. The reference still rounds to 30,886. Even the most distant ends of the two possible rounded cells are at most 2/65,535 apart, below 1/4096. With the reference exact, the largest possible difference over both cells and the reference perturbation is below 0.000016.

The [margin calculation](patch_stability.py) checks source, rounding and comparison thresholds. A change of ε in each original number can move their absolute difference by at most 2ε. When codes stay fixed, only an unrounded reference can move a decoded comparison or the two distance bounds, by at most ε. We check both codes explicitly for the exceptional site. The [integer check](test_patch_stability.py) also recomputes the four corners of each perturbation box and retains the original binary64 example. Run `python -B intervention/test_patch_stability.py` to check the margins, the example and an artificial exact tie.

## Reusing the published patch

The [plan](PatchDecisionPlan.md) specified both the published constructors and no retraining. The [lookup constructor](../penalties/table.py) recomputes its original deterministic fit from the same synthetic training samples on every call. We used that constructor unchanged. The network loads the existing weights. No method was tuned or fitted to these storage outcomes. The numerical test therefore includes reconstruction of the lookup coefficients and does not establish bitwise agreement across linear algebra libraries.

The [flag archive](PatchBits.md) shows how to recover these decisions by sending one bit for each deferred position.

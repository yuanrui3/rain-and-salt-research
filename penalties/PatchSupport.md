# Four lights suffice, and three cannot cross the threshold

On the [33-direction synthetic comparison](PatchMixture.md), the smallest strict reversal uses **four nonzero weights**. The first qualifying face in lexicographic order had higher minus lower mean squared drift about −1.00031874 × 10⁻¹². That is just 3.19 × 10⁻¹⁶ below the chosen cutoff of −10⁻¹². This is a statement about a numerical threshold and a specific matrix. It has no demonstrated visual significance.

| Light | Approximate weight |
|---|---:|
| 0 | 0.00000246421439 |
| 1 | 0.000179864069 |
| 6 | 0.000196515472 |
| 29 | 0.999621156245 |

The [eight-light example](PatchCone.md) had a larger margin. We stopped at the first qualifying four-light face. We did not optimize the size of that margin over all four-light mixtures.

## Finite matrix and arithmetic

The [report](patch-support.txt) starts with 33 integer rows M. Divide by 10²¹ to recover a rounded symmetric version of the computed drift matrix Q. We took the exact mean of opposite binary64 entries and rounded to the nearest unit at that scale, with ties to even. Symmetrizing preserves the quadratic form. For any probability vector p, all products pᵢpⱼ are nonnegative and sum to one. The uniform error from rounding is therefore at most half a unit, or 5 × 10⁻²². This bounds the change from the numerical matrix, without a bound on the preceding physical or lighting model.

We allowed that half unit in both directions. All lower-dimensional faces stayed above the reversal cutoff even after subtracting half a unit. The four-light witness remained below it after adding half a unit. The printed weights are for orientation. The code reconstructs the rational weights from M.

## Why checking interior points works

If a strict reversal exists, minimize the quadratic on a face of smallest qualifying size. Its boundary cannot qualify, so the minimum is interior. Eliminate the last weight using the unit sum. Negative curvature would contradict minimality. A zero-curvature direction at an interior stationary minimum would let us move at constant value until a weight vanishes, contradicting the choice of face. Thus the restricted Hessian must be positive definite.

We checked positive leading pivots using integer elimination, solved the stationary equations exactly, and rejected nonpositive weights. The columns below count exclusions before any witness.

| Size | Failed curvature | On or outside boundary | Safe interior | Witness |
|---|---:|---:|---:|---:|
| 1 | 0 | 0 | 33 | 0 |
| 2 | 28 | 221 | 279 | 0 |
| 3 | 993 | 3,328 | 1,135 | 0 |
| 4, partial | 0 | 12 | 124 | 1 |

A second test checked all 6,017 smaller faces without using Hessian pivots. Let B be the face matrix after adding the threshold allowance to every entry, conservatively subtracting the rounding margin. At a smallest interior negative minimum, Bp equals a negative constant times the all-ones vector. B must be invertible. Any null vector would have coordinate sum zero by taking its inner product with Bp, so we could move along it until reaching a boundary at the same value. Thus the solution of Bx = −1 must be strictly positive in every coordinate. Exact determinant checks excluded this possibility on every smaller face.

The test repeated that lower bound on the regenerated matrix and mixed independently reconstructed scalar lighting responses at the witness weights. The direct result stayed below the cutoff and agreed to within 10⁻¹⁸ squared units. The certificate covers a common set of weights across all storms and sites. Changing the directions, predictor, or threshold changes the question.

[Plan](PatchSupportPlan.md) · [Face search](patch_support.py) · [Independent check](test_patch_support.py)

After the matrix, each row gives size, three exclusion counts and completion or witness status. The last rows give weights in witness order and the signed score.

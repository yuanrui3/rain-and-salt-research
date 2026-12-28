# When can the average hide a broken site match?

The synthetic film example has a **rising average roughness contrast while no retained site increases**. The average rises because 39 sites with zero contrast leave the comparison. Of the 110 remaining sites, 41 decrease and 69 tie. That last statement requires a stronger check than agreement of averages.

As a diagnostic, swap the late scores of any two retained sites after material evaluation. Keep the mask, branch contrasts and all early data fixed. This deliberately corrupts the link between times. A swap preserves the sum over retained sites, so both endpoint means and all three terms of the changing-set decomposition survive. Even the reversal check survives if the reverse comparison uses the same corrupted pairs.

We enumerated all 5,995 unordered site pairs once, including swaps of equal values. Changes within 1e−12 count as ties. The last column counts swaps that produce a larger number of increasing sites than the intact pairing.

| Absolute contrast or distance | Intact up / down / tied | Swaps changing any count | Swaps increasing the up count |
|---|---:|---:|---:|
| Thickness | 0 / 0 / 110 | 2,829 | 2,829 |
| Roughness | 0 / 41 / 69 | 3,538 | 3,538 |
| Normal distance | 22 / 19 / 69 | 3,212 | 1,480 |

For thickness, each swap across the 41 nonzero and 69 zero contrasts produces one increase and one decrease. The product 41 × 69 independently gives 2,829. For roughness, all 41 × 69 cross-group swaps also fabricate an increase. The remaining 709 come from swapping within the 41 nonzero sites.

This is a sensitivity test of the reporting procedure. It supplies no evidence of a misjoin in the original fixed-order replay or a probability of a data error. Coordinate-keyed replay across all four subdivisions reproduced the original counts. A separate calculation permuted complete retained vectors and confirmed the counts and invariant means. Both share the material evaluator. Preserve persistent site identifiers when matching independent captures, and validate the link before reducing to counts or means.

[Paired enumeration](pair_audit.py) · [Vector check](test_swap.py) · [Known-reference controls](test_keys.py) · [Bounds for local moves](JoinBounds.md)

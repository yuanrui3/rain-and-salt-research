# How much does the position of a rounding threshold matter?

## Scope before evaluation

Use invented inputs only. Leave all weather groups, fitted models, reports and decisions untouched. This is a deterministic sensitivity analysis over possible placements of a shared threshold. [Suresh et al. (2022)](https://proceedings.mlr.press/v162/suresh22a.html) use shared randomness in distributed mean estimation. Here a single offset applies to all four entries of a signed contrast and to both alternatives being compared. We make no claim of priority for correlated rounding and propose no change to the deployed interface.

For x in code units and 0 ≤ u < 1, use Q(x,u) = floor(x+u). The published half-up rule corresponds to u = 1/2. Use weights (+1,−1,−1,+1) on late wet, late dry, early wet, early dry. For each record report the range and first two moments of the signed quantized contrast over a uniform offset. Compute the exact distribution by sorting threshold events, grouping coincidences. Check the mean against the continuous contrast and the variance against an independent pairwise formula. Compare with rounding using four independent offsets. These integrals have no empirical probability interpretation.

## Fixed checks

Enumerate all ordered four-tuples on the nine quarter-code values from 20 through 22 inclusive. Verify each distribution by a separate finite grid, including all boundaries and the half-up tie rule. Report counts of exact zero continuous drift with nonzero packed drift somewhere and at the original threshold. Count strict sign reversals at the original threshold and somewhere. Compare variance with independent offsets, retaining ties. Report the largest shared variance. Also test mixed denominators, exact grid values, coincident jumps, permutation symmetries, invalid inputs and endpoints 0 and 255. Require exact rational agreement.

Compare two invented records (20.25,20,20,20) and (20.75,20.25,20,20). Report the fraction of offsets for which the second has larger, smaller or equal squared drift, the original half-up decision and the continuous decision. Verify by direct enumeration. This checks whether a fixed signed comparison alone determines an ordering. Do not infer robustness of the original 164 pairs. Withhold numerical interpretation on any failure.

# Can a direct signed-error test reduce the required width?

This follow-up was specified after inspecting the [endpoint results](Results.md). It reuses their numerical outputs and settings. Publish before checking the new packing and diameter conditions. It cannot change the failed endpoint test.

## Question

For a single code used independently for both branches, what fixed width preserves every signed response to 1/255? For each of the two materials separately, keep indices 0 through 217, phase 100, 16 fixed sites, arbitrary coverage in [0,1] for each history, and exact coverage on reconstruction. The common decoder cannot see order or the other history. Measure absolute signed roughness error and Euclidean error of the signed normal vector at each site. Include every ordered pair, whether or not the histories arise in one storm. Test the proposed **109-label, seven-bit** construction against a 64-label target.

## Lower bound

At full coverage select all even indices. For each distinct pair among them compute the larger of the maximum absolute roughness difference and maximum normal chord over sites. Report the smallest such separation and a witness pair with channel and site. If the minimum exceeds 1/255, the 109 indices must receive distinct labels. Equal labels would give zero reconstructed difference when the two coverages are equal. This lower bound permits arbitrary per-label outputs and nonconsecutive assignments. If the check fails, report it as inconclusive without replacing the selected set.

## Upper bound

Encode i as floor(i/2) and reconstruct twice the label. For each site compute the signed roughness residual (reconstructed minus original) at full coverage for all indices. Include zero. Because coverage scales the residual, the largest minus smallest residual gives the exact worst signed error for independent masks. Report the maximum range, the site and the endpoints attaining it. For normals use twice the maximum endpoint chord at full coverage, valid by the [coverage bound](Coverage.md). Report its witness. This normal bound is sufficient and may be loose. Report all three checks even on failure. If either upper check fails, do not optimize another code on these inputs.

Use the two existing arithmetic paths. Compare all distances, bounds and decisions with absolute tolerance 10⁻¹². Require both to agree and withhold any decision within that tolerance of the threshold. Verify the scalar range independently by explicit pairs and masks 0, 1/4, 1/2, 3/4 and 1. Verify the normal bound on those pairs and masks. Use invented cases first, including a failure of an endpoint budget despite a successful signed test, a code collision and two errors with opposite signs.

If both bounds succeed the minimum count is exactly 109 under these assumptions. The implicit mapping has no table. For N readings it requires ceil(7N/8) bytes including final padding. It offers no reduction of model weights, coverage, or the persistent physical state. No claim of visibility, new storms, engine savings or a new general coding algorithm.

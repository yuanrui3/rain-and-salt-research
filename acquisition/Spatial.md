# Can every light miss a registration fault?

## Fixed design

A deliberately periodic patch makes spatial averaging exact. Reuse the [constructed A and B histories](Plan.md) at the simultaneous target with continuous frost and full coverage. Use the one-step and four-step physical schedules and training phase zero. No further storms, fitting, held-out samples or real measurements. Use the analytic and frozen neural material with the same four directions and fixed view. This changes the spatial sampling only.

Make a 12 × 12 tile on a torus. Let A, B and C in the tile denote surface coordinates (1/8,1/8), (3/8,1/8) and (5/8,1/8), independently of the weather labels. Repeat rows ABC and BAC alternately. In the faulty path only, swap the two rows of every row pair at the four-step schedule in both histories. Leave all physics, geometry, masks, material values and lamps unchanged. Include the correctly attached path as a null. Also apply the same operation to a nonrepeated 12 × 12 grid of cell centres with periodic boundary handling.

At each site form the signed A-first minus B-first response, then the four-step minus one-step drift. Report RMS of faulty minus correctly attached drift for roughness and the normal vector before imaging. Shade each site before pooling. For the image report this RMS for a single site and rectangular box averages of height × width 2×2, 3×3, 2×3 and 3×2. Use every cyclic origin. Include the number of lights whose error exceeds 1e−10 per footprint. Compare sorted joint material records before and after the swap. Keep all sites and negative results.

## Independent checks

For arbitrary scalar images compute the nullity of the stacked linear measurement maps for each square separately, both squares, the squares plus each one of the rectangular probes, and all four together. Count Fourier zeros using exact integer divisibility. Independently check by numerical matrix rank on explicit box matrices at tolerance 1e−10. Verify application against direct cyclic averaging, signed drift algebra by separate computation, state and material channels using the [scalar implementation](verify.py), identity and reversal of the swap. Require agreement within 1e−10. Report discrepancies before interpreting results.

This tests spatial observability in a finite idealization. Extra light directions cannot separate permutations that preserve the complete distribution of material values in each footprint under spatially uniform lighting. Do not infer that a given real camera is blind to such errors, that full rank is sufficient for stable inversion, or that the selected grid models the spatial frequencies of natural ice.

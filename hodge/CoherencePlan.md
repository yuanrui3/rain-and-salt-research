# Why can spatial averaging reverse a lighting comparison?

At the original texture placement, Linear beat Chart for the centre sample and lost for a 5 mm footprint under in-plane lights on the [analytic stamp](BlockResults.md). [Counting edge copies differently](PadResults.md) left every comparison unchanged. Averaging can alter a ranking in two ways. It changes the weight of each site's squared error, especially near the boundary. It also lets signed errors at nearby sites reinforce or cancel. Which contribution is necessary for this reversal?

## Fixed comparison

Reuse the original edge-replicated 672 byte pairs, the same 8 second reference, exact roughness, 165 interior centres and every original light. Use all 16 origins for Linear and Chart. Keep analytic, table and neural results separate. Each material uses its own uncompressed reference. Include every real site in the footprint, without wrapping the patch or moving the centre. This retrospective explanation uses no new training or test groups.

For one representation let E be the 221 by L matrix of signed stamp response errors, one column per light. Let W average sites into the 165 footprints. At 5 mm its separable weights on each axis are (1,14,1)/16. For centre sampling use (0,1,0). Form

    H = (WᵀW) ⊙ (E Eᵀ) / (165 L).

Here ⊙ denotes entrywise multiplication. Subtract the Chart matrix from the Linear matrix before summing. Call the resulting symmetric matrix A. Its full sum is the difference in mean squared response error. Negative favours Linear. Split it into three disjoint sums.

* D sums diagonal entries. It retains the energy and changing support weights at each site.
* B sums ordered distinct-site entries sharing a physical 4 by 4 texture block, including the placement offset.
* C sums entries in different blocks. Both maps use the same placement.

## What the controls mean

Multiply each site's error vector by an independent fair sign, shared across lamps and both representations. Expected difference is D. Instead draw one common sign per block. Expected difference is D + B. These are algebraic controls on residuals. Neither requires synthetic signs in a rendered image.

For either partition of sites into groups, sum A over every ordered group pair to give matrix M. The quadratic form on independent signs has mean trace(M) and variance 4 times the sum of squared strict upper triangle entries. Distinct unordered pairs have zero covariance even if they share one index. Report the standard deviations as scales for the intervention. They give no sampling uncertainty across independent surfaces.

## Decisions before decomposition

The primary question is whether cross-site terms are necessary for the original analytic in-plane reversal at (0,0). Require a strict centre win, a strict full 5 mm loss and a strict 5 mm win for D. If D already loses, support weighting alone retains the loss. A tie fails the primary test. Separately ask if cross-block terms are necessary for the loss when within-block terms are retained, requiring a strict win for D + B and a strict full loss. These statements concern the specified deletion of terms. They cannot assign a physical cause to a particular encoder step.

Use 1e−16 as an absolute tie tolerance in mean squared intensity differences. Report centre, D, B, C, D + B, full sum, both standard deviations and all decisions, including ties, for each placement and light group. Count the centre-to-footprint reversals in both directions by material and light group. Report how often the diagonal and within-block controls recover the centre decision among strict reversals. Never use secondary placements to overturn the primary result.

Independently accumulate all three components by visiting each footprint and pairing samples directly. Require agreement to 1e−16 absolute plus 1e−10 relative. Check original RMS values to 1e−12 against the stored scores, including the original RMS tie rule separately. Verify all decoded maps with the second reader. Require exact geometry support, zero off-diagonal terms at centre and agreement with exhaustive sign assignments on small fixtures. Stop interpretation on any mismatch.

Run `python -B hodge/test_coherence.py` on constructed data. Only after publication run `python -B hodge/coherence_score.py`.

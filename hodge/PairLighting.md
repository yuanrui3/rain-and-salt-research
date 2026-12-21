# Do the compression results survive a change of observable?

In [the paired experiment](PairResults.md), coding two normal maps using the mean and half difference in a fixed chart reduced the error in the signed normal change by 49.5% in one eight-second example. That percentage concerns vectors. A person sees reflected light. We ask the narrower question of whether the direction of this advantage survives synthetic shading. Publish this plan before computing the new light scores. This is follow-up work on an inspected replay. No new fitting, threshold selection or claims about perceptibility.

## Fixed design

Use [the earlier lighting operator](../area-average/Lighting.md), twelve directions, overhead view, all 221 registered sites and 165 interior scoring sites. Keep both branches and all five times from that test (2, 8, 12, 14 and 16 seconds). Omission and stamping each use their original material-specific roughness map throughout. At each time compare the original pair of unit normals with the five reconstructions in [the 476-byte protocol](PairPlan.md). Use the original outgoing Split transform for every comparison. Do not cross payloads with other decoders.

Use each of the analytic material, fitted table and neural material as its own uncompressed reference. This isolates normal coding error from material fit error. Charge 476 bytes for both normal maps together. The roughness maps, decoder choice and coordinate system are known to the caller. This budget does not cover the whole material.

Shade before integrating. Use centre samples and matched averages over 5 mm squares. For each of the twelve lamps compute three RMS values over the 165 interior sites:

1. The reference stamp-minus-omission intensity, relative to zero.
2. The endpoint prediction error over both branches together.
3. The error in the signed stamp-minus-omission intensity.

Average squares equally within the eight planar or four off-plane lamps before taking square roots. Report both groups and all individual lamps. Check the static and cleared controls at 2, 14 and 16 seconds, retaining any unexpected nonzero response. Report negative incident and half-vector dot product counts on both branches including the border. Keep clipped values in the scores. No ratio when the denominator is zero. Do not weight by the size or support of a mark.

## Decisions

The primary comparison is Linear versus Chart at 8 seconds with the analytic material. Require strictly lower signed response RMS for Linear in all four combinations of lamp group and sampling width. Treat a difference of at most 10⁻¹² in either direction as a tie. A tie, a failure to decode or a nonpositive normal z prevents a positive decision. Record endpoint errors alongside response errors even if their directions disagree. Do not require the same fractional reduction as the one measured for vectors.

Use the same comparison at 12 seconds as a control. Report the same contrasts for each fitted material and Arc versus Linear, Chart versus Separate and Coupled versus Separate as secondary results. For the primary case count individual lamp wins, ties and losses at each width. Retain all times. Archive the absolute errors, including small changes. The comparisons are dependent.

## Checks

Require the original material outputs, masks and coordinates to agree with the previous replays. Check the decoded normals against the archived vector errors. Verify the implementation of the light law with a separate scalar expression, the sampling operation with quadrature and the three RMS measures by independent summation. Test a flat pair, exchanged branches, a common intensity offset, loss of a response, opposite signs, wrong roughness, a border impulse, both lamp groups and a deliberately altered archive.

This is an intensity proxy with no exposure, sensor model, display curve, visibility threshold, shadowing or dynamic lighting. It cannot measure player perception.

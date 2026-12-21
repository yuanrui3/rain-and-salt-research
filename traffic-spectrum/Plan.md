# How much must two field methods disagree on changes between visits?

The [earlier volume audit](../traffic/README.md) used photogrammetry alone. A separate comparison in [Ferenčík et al. (2022), §§2.3, 2.7, 2.8, 3.4 and Tables 9–10](https://doi.org/10.3390/f13070976) reports differences between manual and photogrammetric changes in volume on the UAT plot. The paper gives a mean and standard deviation but does not tabulate the paired changes by pass in Table 10. We have inspected these summaries. Fix the following retrospective calculation before evaluating bounds.

## Data and target

Use n = 12 and sample standard deviation s = 44.903 litres from Table 10. Use the stated mean 65.25 L only to check compatibility of illustrative histories. Check the reported standard error 12.962 L, degrees of freedom 11 and t statistic 5.033778 allowing half the last displayed digit. Require at least one common set of moments compatible with those four printed values. Use the SD interval alone for conservative outer bounds. No distributional assumption or inference from a p value.

The UAT schedule lists post-pass visits 1, 2, 3, 4, 5, 10, 15, 20, 25, 30, 35 and 40. Table 9 shows baseline and only nine of these. Check the visit count and the exact subset against the public transcription. Condition on the 12 differences representing those post-pass visits. Do not silently join the twelve to the nine, infer a travel direction effect or assume that visits are equally spaced. Use no unreported readings, graph digitization or survey images.

Write e for manual minus photogrammetric volume reduction since baseline. For any pair of post-pass visits the disagreement about the change between them is the difference of e. A constant bias cancels. Report in litres the following root mean squares, giving each edge equal weight.

1. All 66 unordered visit pairs.
2. The 11 consecutive visit pairs in the full list.
3. The eight consecutive visit pairs when restricted to the nine Table 9 post-pass visits, and the three consecutive pairs restricted to passes 10, 20, 30, 40. Exclude baseline everywhere. Never turn a skipped observation into a missing physical pass.

For each graph use the smallest and largest eigenvalues of its unweighted Laplacian on the subspace perpendicular to the constant vector to obtain sharp bounds from the mean and sample SD alone. Include isolated vertices in the 12-vector. If the graph is disconnected, exhibit a zero witness. Report central values at the printed SD and outer endpoints for half-unit rounding of that SD. The primary test asks if the full consecutive record forces nonzero disagreement after any constant correction and whether this persists on either restricted record. Retain zero lower bounds.

## Verification and limits

Use analytic path and complete-graph spectra and independently build each incidence matrix from pass identities. Compare the projected eigenvalues within 10⁻¹¹ absolute. Construct low and high witnesses with a common compatible mean and SD, check their centered norm, then calculate each edge directly. Require RMS agreement within 10⁻⁹ L. Verify that a common translation changes no contrast. Check manufactured flat, alternating, missing-vertex and wrong-baseline cases. Record discrepancies before interpretation. No held-out data, fitted predictor or simulator score. The bounds apply to the disagreement between two measurement procedures. Neither is established as ground truth. They cannot identify a particular pass, the cause of any discrepancy, the shape of a rut, elapsed time or the appearance of its surface.

Source for derived quantities and visit identities is M. Ferenčík, Z. Dudáková, M. Kardoš, M. Sivák, K. Merganičová and J. Merganič, [Forests 13, 976](https://doi.org/10.3390/f13070976), © 2022 the authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We converted cubic metres to litres. No raw measurement series is reconstructed.

# Can a known input protect a material contrast?

## Question before scoring

In the [quadratic example](Calibration.md), a uniform half-loss standard gives the largest guaranteed tolerance to bounded readout errors. That conclusion depends on a response family with fixed endpoints. Does the same standard help distinguish two equal-mean fields when the response is one of our [two synthetic ice materials](../materials/Design.md)?

This is a transfer diagnostic on a training phase. The candidate responses are the fixed analytic generator and the existing network, treated as two discrete possibilities. No fitting, held-out surfaces, new weather histories, real ice or vegetation data. We have already seen other results for both functions. We have not scored this comparison. We borrow the [two input pairs](Patch.md) solely as a test pattern for frost. We assume no physical connection between trampling and freezing.

## Freeze the readings

* Use `materials/ice.py` in float64 with phase 0, mask 1, continuous inputs and the archived network. Use the 16 centres of a 4 by 4 grid on the unit square in lexicographic (u,v) order, as in the [rounding diagnostic](../penalties/nonlinear.py). Compare the two patterns separately at each centre.
* Primary geometry uses the same material coordinate for both contributions to isolate local nonlinearity. In a separate spatial control move only the second contribution by +1/64 in u. Keep the same geometry for both patterns and every standard. No interpolation or byte rounding.
* At each coordinate pair combine outputs with weights 8/9 and 1/9. Pattern B has frost (1, 1/2), pattern S has (59/62, 55/62). For standards use (t,t) with t = 0, 1/2 or 1, each tested separately. Score roughness and three-component tangent-space normal separately. Average vectors without renormalizing. These are material buffers, with no lighting, camera model or visibility threshold.
* For each pattern one response function governs both the pattern and the standard. The function is unknown to the decoder. The comparison deliberately allows different candidate functions to explain the same reading. It never switches functions within one explanation.

## Error tolerance and checks

For each channel use maximum absolute component difference. For every ordered pair of response functions i and j, let d(i,j) be the distance between B under i and S under j. Let c(i,j,t) be the distance between the two corresponding responses to the same standard. Compute three distances per centre and channel.

1. Matched distance M is the smaller of the two d(i,i).
2. Target-only distance U is the minimum d(i,j) over all four pairs.
3. Joint distance J(t) is the minimum over the same four pairs of max(d(i,j), c(i,j,t)).

For any distance above, half its value is the first common per-component absolute error bound at which two feasible observations can touch, allowing arbitrary errors in the closed boxes. Use a numerical tolerance of 10⁻¹² for comparisons of distances. Require U ≤ J(t) ≤ M and J(0) = U at every site. Independently check by intersecting observation boxes at half the computed distance and immediately below it (subtract 10⁻¹⁰ when possible). Recompute weighted readings from nine samples with eight copies of the first. Pooling inputs first must give zero matched distance. A base-only material must have zero matched distance on both channels. Stop interpretation on a failed check.

## Reporting and interpretation

The primary question is whether J(1/2) exceeds U anywhere for roughness at the repeated coordinate. Report a null if the count is zero. Count separately where U < M, where J(1/2) reaches M from below, and where J(1) beats, ties or loses to J(1/2). One strict win for t = 1 disproves universal middle-standard optimality for this fixture. A tie cannot establish optimality over untested standards. Repeat for normals and the shifted control, keeping all four groups separate. Publish all distances and group medians of the half-distances, including zeros. These are deterministic opportunities for ambiguity on a small grid. They give no population rates, perceptual gains or guarantee for an unmodelled third response.

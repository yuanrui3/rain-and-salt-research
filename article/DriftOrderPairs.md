# Storage on the inspected storms

[Plan](DriftOrderPairsPlan.md) · [Scores and transitions](drift-order-pairs.txt) · [Calculation](drift_order_pairs.py)

The grid showed that rounding can change a ranking. How often did it happen here? Zero of 164 pairs changed labels in any tested storage variant. Both pooled drift scores stayed higher for the joint weighting arm (both) than for main. The binary64 gaps were 0.0001093101 for roughness and 0.0000184053 for normals. After binary16 storage they were 0.0001085653 and 0.0000189388, with the latter falling to 0.0000184579 after normalization.

We reproduced the frozen cross-fit and checked its trace against the archive, with no new fit choices. We kept the same frost bytes and reference gates, rounded only neural material outputs, then widened for arithmetic. For each arm take late wet minus dry contrast less early wet minus dry contrast. Measure its RMS across 16 sites using vector lengths for normals. Pool squared lengths before taking the root. Gates were open on both histories for 84 pairs, one for 17 and neither for 63.

L, T and H mean lower, tied within 10⁻⁹ and higher drift for both relative to main. The first letter denotes binary64 and the second the stored variant. Roughness had 10 lower, 136 tied and 18 higher. Normals had 8 lower, 136 tied and 20 higher. A triangle bound on output displacement certified only 67 raw normal labels at binary16. [Repeated inputs](DriftOrderKeys.md) explain why stability is easier here than that bound suggests. These are inspected training pairs. The test measures neither GPU arithmetic nor visible changes.

[What if the choice of neighboring levels changes?](DriftOrderRound.md)

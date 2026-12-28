# Why 136 comparisons tie

[Plan](DriftOrderKeysPlan.md) · [Counts](drift-order-keys.txt) · [Calculation](drift_order_keys.py)

At fixed sites and phase, the reference gate and frost byte select one output vector. All closed inputs share a key. Give the four keys in wet early, dry early, wet late and dry late order weights −1, +1, +1 and −1. Combine repeated keys to get coefficient vectors a for main and b for both.

For scalar lookup v the squared drift difference is vᵀ(bbᵀ − aaᵀ)v. If it vanishes for every v, evaluating at basis vectors and their pairwise sums gives bbᵀ = aaᵀ. Either both vanish or they span one line and have equal length, hence b = ±a. Conversely either sign guarantees identical lengths for every lookup, including vector outputs by summing coordinates. Fixing the closed value does not restrict this proof because both coefficient sums vanish.

Of 164 pairs, 112 cancel within both arms, 24 have identical nonzero coefficients and none have opposite nonzero coefficients. These identities explain all 136 ties in each channel. The [remaining 28](DriftOrderForm.md) require a separate sign analysis.

The table reports total certified / ties / strict / additional over plain. Plain sums RMS endpoint displacements across both arms by the triangle inequality and compares with the gap's distance to the nearer tie threshold, allowing a 10⁻¹⁵ guard. Next we add universal ties. Grouping first cancels repeated inputs and charges each key's displacement times its absolute net coefficient per arm. Finally we clip each arm's length interval at zero before differencing.

For binary16 raw normals the counts progress from 67 to 138 to 151 to 151. For normalized normals they go from 91 to 162 to 163 to 163, and for roughness from 24 to 160 to 160 to 160. Clipping added nothing. Failure to certify leaves a label unresolved by the bound. Only the structural equalities are independent of the measured displacements.

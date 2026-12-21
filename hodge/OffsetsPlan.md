# Can every slope histogram replace registered normals?

Prospective deterministic example. The [single-scale check](Profile.md) suggests retaining the energy of adjacent differences. Strengthen that summary substantially. Suppose the decoder receives the exact height histogram, the first and last heights and the full signed increment histogram separately for every positive integer offset on an open line. No coordinates of the increments, cross-time links or side information identifying the history. Can it always tell whether a surface changed across a gap?

## Construction and scope

Use the interleaving idea of [Acharya et al.](https://arxiv.org/abs/1403.2439), applied here to slope sums. In integer ticks use four consecutive blocks at offsets (0,2,1,0), each with eight samples. In A add (0,0,1,−1,0,0,0,0) to each offset. In B add its reversed negative. Add one tick to all heights to make them nonnegative. One tick is a quarter of the sample pitch. Compare A followed by A to A followed by B, without wrap-around. Both initial surfaces are known exactly. These are possible endpoint fields, with no claim of physical transitions, monotone growth or prediction under known dynamics.

For every lag compare signed differences with multiplicity. Test equality of height histograms, endpoints and the first and last slopes. Exclude transformations of the complete profile by translation, cyclic shift, reversal, vertical offset or vertical sign, including compositions. Verify that all lags match by a separate pairing of source and target indices. Give a general proof or narrow the claim if any test fails.

## Registered effects

On each of the 31 adjacent intervals use the normal (−s,0,1)/√(1+s²) for forward slope s. Report the number of changed intervals and RMS Euclidean normal displacement. Under the two fixed unit lights (±0.6,0,0.8) use max(0, normal dot light), with no other shading. Report RMS differences and check the response histograms. Report a lower bound on worst-case RMS error for any one common prediction given the summaries, and check whether the arithmetic midpoint realizes it for unrestricted responses. Restrict any one-bit sufficiency statement to this known pair. Include a coordinate-sensitive control and an altered profile. Verify the numbers independently and draw the registered comparison. Preserve failures. No prior scores, captures, sensors, engine tests or reserved groups enter this example.

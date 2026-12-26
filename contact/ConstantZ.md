# Why the two-byte code kept the same groups

This explanation follows inspection of the [two-channel results](TwoChannelResults.md). The [planned comparison](TwoChannelPlan.md) used a square root to reconstruct z. Here we ask why dropping z never merged two groups on this particular grid.

For nonnegative z the signed quantizer rounds 127z to the nearest integer, with ties upward. Its top code starts at 126.5/127 = 253/254 ≈ 0.996062992. The minimum neural z was 0.996111565 and the minimum analytic z was 0.996213880. Thus every third code was 127. Equality of the first two codes already implied equality of the entire triple. This proves that every within-site pair retained its group membership. It also explains the identical maximum hidden angles without appealing to the smoothness of the fitted shader.

The decoded directions can still change. At transverse codes (1,0), for example, B normalizes (1,0,127) while C normalizes (1,0,√16128). These point in slightly different directions.

## A conditional exact alternative

If an encoder verifies the bound on the whole table, it can store the two transverse bytes and append 127 during decoding before applying B's usual normalization. This recovers B's integer triples exactly, including all their existing quantization error. It does not recover the continuous normals. A mixed collection would need a way to identify eligible tables and a fallback for tables that fail. The 512-byte dense payload for 256 directions excludes that metadata. No engine memory or speed measurements were made.

The margin is narrow. The minimum neural z clears the threshold by less than 0.000049. A different surface or stronger tilt could cross it. Run `python contact/test_constant_z.py` to check both shader evaluations, the adjacent floating-point inputs straddling the threshold, the published group differences and the exact restoration.

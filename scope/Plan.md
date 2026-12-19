# Exact check for a proposed loss on a matched quartet

Fix one scalar channel and one registered site. The four predictions cross two matched histories (minus and plus) with two ways of advancing exactly the same path (single call and split calls). Within each history the target is identical across schedules. Subtract the negative branch from the positive branch to define the signed response. Each cell has equal weight. Work before masking, clipping or pooling across sites.

For residuals indexed by history sign h and schedule sign s, project onto 1, h, s and hs by taking the mean after multiplication by each basis function. Call the four resulting coefficients B, H, S and I. Test three identities.

1. Endpoint mean squared error equals B² + H² + S² + I².
2. Mean squared error of the signed history difference over the schedules equals 4(H² + I²).
3. Mean squared disagreement between predicted schedules over the histories equals 4(S² + I²).

Use exact rational arithmetic over every quartet with entries in {−1, 0, 1}. Use targets 2 and 5 to include a nonzero physical effect and repeat with both targets 2. Verify the total objective for weights (0,0), (1,0), (0,1), (1,1) on the two added penalties. Check all four pure modes. As a negative control give both histories a target shift of one on the split schedule and predict those targets exactly. Expect zero residuals but unit raw schedule disagreement. Keep failures and do not adjust the design after running.

This is an algebra check. No physical example, holdout, fitting, diagnosis of a trained network or decision threshold is involved. These weights test arithmetic only.

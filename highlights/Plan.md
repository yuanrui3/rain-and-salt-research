# Can a time interpolation score identify the cause of a highlight?

We fixed this synthetic test before computing its scores. It uses no photographs. The test checks whether an intensity comparison can distinguish two explanations, and whether an event between observations can be reconstructed from time alone. It makes no change to the eligibility rules for a real sequence.

## Data and separation

Use 100 ranks r from 0 to 99. The simulated clock reads t = r(r + 1) in arbitrary units. Fit on ranks 0–34 and 65–99. Omit 35–39 and 60–64 entirely. Evaluate 40–59 once as a window. The analysis patch has 64 fixed samples, indexed i = 0,…,63 in row order. A separate stationary panel has 16 samples of intensity 1/8. The synthetic camera records linear intensity with no noise or motion. All samples must lie strictly between zero and one and remain visible. There is no brightness adjustment.

The base response A is 1/2 at indices 0–3 and 1/4 elsewhere. Write B = (1 + i mod 8)/32 and q = t/16384. Use the following five cases.

1. Static surface and lighting. The patch is A.
2. Varying surface response under unit light. The patch is A + Bq.
3. Fixed response A under local illumination 1 + Bq/A. Only the patch receives this illumination.
4. Fixed response A under uniform illumination 1 + q. The panel receives this factor too.
5. A transient adds 1/8 at indices 0–3 during ranks 45–54 inclusive and then disappears. The underlying surface is A. This is an imposed change in observed intensity with known support, without a physical melting law.

Score all five by the simulated clock. Separately repeat case 2 with rank as the only clock to test sensitivity to irregular sampling. This is an intentional timing error on a fixture with known times. Do not mix time bases. A clock conflict in real data still blocks a time comparison.

## Readouts and checks

Compare a per-sample mean over all 70 fitting ranks, nearest fitting observation with earlier ties, and linear interpolation between ranks 34 and 65. The primary difference is interpolation MAE minus the smaller of the two control MAEs over the whole window. Average absolute errors over samples then over frames. Report all three panel MAEs and panel drift from its first value. Drift is a diagnostic distinct from prediction error.

For each prediction compute framewise absolute error of the 95th percentile using linear quantiles. Report mean intersection over union (IoU) of sets strictly above the pooled fitting patch's 95th percentile. Include only nonempty unions in this mean, give their complement as an empty count, and leave the mean undefined if all unions are empty. Report the pooled threshold, common coverage and clipping. Do not resample frames or pixels for inference.

Independently recompute the predictions and summaries using scalar rational arithmetic and explicit set intersections. Check the earlier tie rule with a midpoint. Replace every excluded sample, including the buffers, and require unchanged predictions and threshold. Require agreement within 1e−12, with exact counts and masks. Report any failed check before altering the test.

## Predictions and limits

- The static case should tie. Under the correct clock the affine response should interpolate exactly within tolerance and beat both controls. Rank should introduce error.
- The local lighting and surface cases should be observationally identical even with the panel. A gain on both would rule out using this gain alone to attribute a material change. Global drift should be detectable on the panel even when interpolation predicts it perfectly.
- The static and transient cases must give identical predictions. A strictly positive transient error with zero primary difference would show a missed event despite a tie.

These are constructed examples without independent weather histories, measured material properties, shape change or a learned predictor. They cannot validate action persistence, recover normals or roughness, or establish whether a particular photographed scene passes the controls.

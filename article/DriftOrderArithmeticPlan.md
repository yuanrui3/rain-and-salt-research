# Which explicit arithmetic paths keep the normalized advantage?

The [ideal unit result](DriftOrderUnit.md) and [uniform error budgets](DriftOrderError.md) are known. Reuse the 164 pairs, registered sites and complete adjacent half table choices. Replace the normalization calculation only. For each triple (x,y,z) compute t = (x² + y²) + z², then d = sqrt(t), then (x/d,y/d,z/d). Use nearest-even for each multiply, addition, square root and division. Do not fuse operations. Preserve subnormals. Test the following output paths without selection.

1. Binary32 throughout after widening the half inputs.
2. As above followed by a final round to binary16.
3. Binary16 throughout.
4. No normalization, as an exact replay control.

Reject nonfinite values or nonpositive t. Compare real-valued vectors as stored with exact integer contrast arithmetic. Use the same minimum-degree elimination, width limit and direct replay as the ideal normalization check. Report pooled min, max and nearest input control, site sign counts, number of triples and maximum vector error against exact normalization (within 10⁻¹²). Compare the error upper bound with the arbitrary-direction budget, retaining exact scores even if the sufficient condition fails. Do not treat a CPU arithmetic path as a hardware measurement.

Verify every operation independently by exact midpoint inequalities with tie parity, including squared midpoint comparisons for square roots. Include negative components, axes, subnormals, ties and rounding after widening. Verify the signed extrema by a second elimination order. Keep the no-normalization control identical to the [adjacent half calculation](DriftOrderRound.md). No changes to input data, gates, trained models or held-out groups.

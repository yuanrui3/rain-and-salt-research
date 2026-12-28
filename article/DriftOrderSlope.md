# Measuring a departure from the linear ramp

[Plan](DriftOrderSlopePlan.md) · [Scores](drift-order-slope.txt) · [Calculation](drift_order_slope.py) · [Independent check](test_drift_order_slope.py)

The [step examples](DriftOrderSteps.md) allow steep jumps. To measure how much the pooled comparison depends on nonlinearity, let each adjacent byte increment lie between (1 − r)/255 and (1 + r)/255. The endpoints of f remain 0 and 1. Use the same scalar material 1/4 + gate × f(byte)/2 at all 164 pairs. The linear ramp gives a positive summed squared drift difference of 3.1880980173 × 10⁻⁵ for both minus main.

Write zᵢ = 255(f(i) − f(i−1)) = 1 + δᵢ. Each key at byte x contributes its gate times the first x entries of z summed and divided by 510, plus the common constant. The constant cancels in each contrast. Substituting these linear sums into the [key matrix](DriftOrderForm.md) gives a quadratic zᵀHz up to positive scaling. We use exact integers by clearing the gate denominators. An initial implementation counted some prefix contributions repeatedly and produced an impossible ramp score. We corrected the two suffix passes before interpretation. The independent check reconstructs every entry from the four schedule cells and checks the ramp against direct evaluation.

Let h = H1, C = Σhᵢ and m be the median of h. Since Σδᵢ = 0, the linear term equals 2Σ(hᵢ − m)δᵢ. Put L = 2Σ|hᵢ − m| and B = Σ|Hᵢⱼ| over all entries. Then

    zᵀHz ≥ C − rL − r²B.

Here L/C ≈ 8.51447831 and B/C ≈ 8.71594909. On the grid with spacing 0.0001 this certifies positive drift difference through 10.59%. For a feasible test, increase the 127 lowest row sums' increments by r relative to the ramp and decrease the highest 127 by r, breaking ties by index. Leave the median unchanged. This attains the worst linear term, but need not minimize the quadratic. The first negative grid point along this direction is 12.22%.

A [box calculation](DriftOrderBox.md) narrows this gap. All percentages here refer to adjacent slopes relative to the linear ramp. They give no storage error rate or visual threshold.

# Equal average weights can hide unequal lamp timing

For the neural material, a common mixing weight between 49.8% and 50.2% keeps the RMS timing error below twice the error at equal weights. Let each lamp move within those same limits, keeping the average at exactly 50%, and the worst error rises to 2.75 × 10⁻⁶. That exceeds twice the original 1.06 × 10⁻⁶.

In this synthetic case **balancing the four weights gives the same worst error as leaving their mean unrestricted**. This exact tie holds for both materials at every radius. It follows from the sign pattern in this example. It need not hold for another material or lighting setup. A [four-sweep test](SweepSlots.md) studies a missing acquisition.

## A four-dimensional bound

As in the [common-weight calculation](SweepBalance.md), take the signed errors X and Y of the two crossed acquisitions relative to simultaneous measurement. Both have 16 rows and four lamp columns. Put M = (X + Y)/2 and V = X − Y. Lamp j uses weight 0.5 + dⱼ on X. Its error column is Mⱼ + dⱼ Vⱼ.

The mean squared error is convex in the four deviations. On the cube |dⱼ| ≤ r it attains a maximum at a corner. Under the extra condition Σ dⱼ = 0, two interior coordinates could move oppositely, so a vertex has at least three coordinates at their limits. The fourth must also be at its limit to cancel their sum. Thus the slice has six corners, each with two positive signs. A common deviation instead gives two endpoints.

At any corner the squared RMS is A + r B + r² Q. A and Q are the mean squares of M and V. Define lⱼ = 2 Mⱼ·Vⱼ / 64. For common deviations the largest B is |Σ lⱼ|. With balance it is the sum of the two greatest coefficients minus the other two. Without balance it is Σ |lⱼ|. Each material here has two positive and two negative coefficients. The unrestricted maximum is therefore attainable under balance.

## Results

The first two numbers give maximum RMS errors at radii 0.002 and 0.05. The last two are the largest symmetric radii that keep the error within twice the equal-weight error and within the smaller error of the two matched sweeps, respectively.

```
reference common 2.074250883e-06 4.32547590118e-05 0.00206146397602 0.05925974208
reference balanced 2.75004352718e-06 4.41868729835e-05 0.00126277161845 0.0581784243216
reference free 2.75004352718e-06 4.41868729835e-05 0.00126277161845 0.0581784243216
neural common 2.06899205817e-06 4.31249314402e-05 0.00207524351997 0.0593817354243
neural balanced 2.74766271816e-06 4.40622601397e-05 0.00126906154159 0.0582911205949
neural free 2.74766271816e-06 4.40622601397e-05 0.00126906154159 0.0582911205949
```

Run `python -B acquisition/test_sweep_lamp.py` for the [planned checks](SweepLampPlan.md). Direct lamp indexing and numerical bisection verify the bounds. A simultaneous reset gives zero timing error. The single constructed weather pair, continuous frost and shared weights across sites limit the scope. This is a sensitivity test of the mixing rule, with no measured lamp imbalance.

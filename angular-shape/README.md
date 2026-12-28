# When increasing brightness is still the wrong shape

A sweep can brighten from left to right yet flatten too early for a flat GGX material. At fixed illumination and viewing zeniths, the model in the [original study](../snow-angle/Plan.md) requires slopes to increase or stay even when measured against **1 − cos φ**, where φ is relative azimuth. The [derivation](Plan.md) extends that requirement to higher orders and gives an error bound for each violation.

A synthetic example separates these tests. On the interval [0,2], the curve (1+x²−x³/8)/10 rises and is convex. Its third divided difference is negative for any four distinct points. So even perfect agreement with the first two requirements can hide a mismatch.

Run from the repository root with Python and assertions enabled.

```sh
python -B snow-angle/test_order.py
python -B angular-shape/test_shape.py
```

The first script checks direction conventions against explicit unit vectors. The second checks 104 rational examples on five nodes and tests every subset of two or more nodes in 72 synthetic sweeps at 80-digit precision. Each sweep has seven nodes. The direct formula and its rearrangement must agree to within 10⁻⁶⁰ on the synthetic grid. These tests need no external files.

This follow-up uses the [same three specimens](../snow-angle/Results.md). The design follows inspection of the original order results. The [measured comparison](Results.md) reports each order separately and includes the exclusions. A lower bound for separate inequalities cannot prove a joint fit, establish an instrument error budget or identify a physical cause.

## Why keep nonconsecutive directions?

On the synthetic cubic above, use the five azimuths 0°, 60°, 90°, 120° and 180°. Testing only consecutive sets of four gives a maximum third-order fractional bound of 3/421, below 1%. Omitting the middle direction instead gives 1/70, above 1%. The [additional check](test_angular_witness.py) also tests an irrational spacing and all maximizing subsets at the three exact cutoffs on seven alternating readings. This example concerns one inequality at a time.

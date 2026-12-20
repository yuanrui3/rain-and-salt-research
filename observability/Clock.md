# Can one clock offset align all readings?

A single timing calibration must apply to every site and every prediction on that clock. Matching each reading to its own best time can hide incompatible timing requirements. This check uses only declared support, before any image or probe values enter the analysis.

## Examples

Suppose a reference observes the same site at time 0 and two predictions sample it at −1 and +1 ticks. The common clock offset can lie anywhere from −1 to +1. Each prediction separately can coincide with the reference. No common offset aligns them both. The best mean discrepancy is 1/2, reached at either endpoint. Between the endpoints it is 1.

Even the worst discrepancy may be a limit. Give the reference half its weight at time 0 and half uniformly over [0, 2]. Give the prediction half at 0 and half uniformly over [−2, 0]. A delay of zero matches the two points and gives discrepancy 1/2. For any positive delay s up to 2, the points miss and the uniform parts overlap by s/4 in mass. Discrepancy is then 1 − s/4. It approaches 1 as the delay shrinks but never equals 1. Replacing points with positive exposures would change this example.

## Calculation

Use the [joint site and time discrepancy](Sampling.md) on one acquisition, surface, nominal clock and observable. The offset is added to all predicted sample times relative to the reference. Its independently calibrated bounds are integer ticks, but the offset itself may be any real number in the closed interval. This describes a fixed delay. Clock drift, uncertain exposure shapes and motion across sites require other models.

Each source and method gets one discrepancy. Also average the discrepancies with equal weights across sources and methods at each common delay. The [implementation](clock_band.py) returns all individual ranges and the range of that mean under key `None`. It reports an attained minimum and a supremum with a witness offset if attained. Witnesses need not be unique.

1. At each site collect the differences between all reference and predicted interval endpoints, including point times. Retain those within the calibrated limits and include the limits themselves.
2. Between consecutive differences the endpoints stay in the same order. The overlapping uniform densities on each segment are constant and each segment length varies affinely with the shift. Point masses do not match on an open segment of shifts. Thus the discrepancy, one minus the common mass, is affine there. The mean inherits this property.
3. Evaluate each boundary exactly. Evaluate the two trisection points in each open segment to recover both one-sided limits. The uniform contribution is continuous. Point coincidences can only lower the discrepancy at a boundary. A minimum is attained. A supremum is attained exactly when a boundary or an interior sample realizes it, since an affine function with an interior maximum must be constant on that segment.

Zero minimum of the mean says a common alignment exists. Only a zero supremum certifies alignment for **every** allowed offset. Keep the [direct comparison rule](Sampling.md) and the nominal discrepancies. Do not select a favourable delay to admit an otherwise excluded score. This is a sensitivity calculation for declared temporal support. It cannot calibrate a clock, bound a material error without additional assumptions, or determine whether the methods agree in value.

## Verification

Run `python -B observability/test_clock_band.py` from the repository root. The [independent tests](test_clock_band.py) expand 60 constructed manifests onto sixths of a tick, using separate masses for instantaneous readings and positive exposures. They verify the extrema and witness offsets, including the distinction between an attained worst case and a limiting value. All examples are synthetic.

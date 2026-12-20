# One surface seen from several heights

A material may pass every test within each viewing sweep and still brighten too much between sweeps. The [design](Plan.md) bounds the ratio of any two readings for a mixture of flat GGX lobes and constant diffuse reflection. Its assumptions and the order of the comparisons are fixed before computing ratios from the measurements.

[Measured results](Results.md) show the same pair of views contradicts the specified flat material for all three snow specimens at 700 nm.

Run the synthetic proof checks with Python and NumPy from the repository root.

```sh
python -B cross-view/test_bound.py
```

The [bound calculation](bound.py) uses integer intervals scaled by 10⁴⁸. To enclose cos 70° it bisects 6x − 8x³ = √3 on [0,½], using the triple-angle identity and integer comparisons. Every square root uses an integer floor and ceiling. The roughness domain is continuous. Endpoint evaluations enclose both monotone factors on each of 2,048 intervals in squared width.

The [independent checks](test_bound.py) use trigonometric series, direct light and viewing vectors, and the tangent form of the distribution. They verify 21 viewing geometries and 43,029 geometry and width combinations at 80-digit precision. The comparison allows 10⁻⁷⁰ absolute error for series and decimal rounding, including the exact value of cos 60°. This allowance applies only to the check. It leaves the integer bounds unchanged.

A second floating point calculation checks the two ends of all 294 ratio enclosures. The direct calculation tests the midpoint of each interval plus two additional widths at four Fresnel settings. These 2,410,800 checks also cover both directions of each cross-zenith comparison. They supplement the analytic argument for the whole parameter range. The tests require no original scans.

# Two finite changes that leave all four readings unchanged

The [diagonal ambiguity](RingGain.md) extends from small perturbations to a change in roughness from 0.2 to 0.8 for two of the three starting tilts tested. The third fails within the specified interval.

Both normals point along the same diagonal in the tangent plane. Tilt length is the magnitude of that tangent component. The starting gain is one. The fifth column of measurements below uses the vertical lamp only after solving for the other four.

| Initial tilt | Alternative tilt | Alternative gain | Angle between normals | Vertical brightness difference |
|---:|---:|---:|---:|---:|
| 0.001 | 0.00268349 | 0.44070823 | 0.096457° | 0.447423 |
| 0.010 | 0.02681125 | 0.44115194 | 0.963388° | 0.446056 |
| 0.100 | No match | — | — | — |

Along the diagonal each opposite pair has the same positive ratio. This ratio increases strictly with tilt on [0, 0.1] for each of these roughness values. At the largest initial tilt the target log ratio exceeds the maximum attainable log ratio by 0.213643. We kept the original upper limit. This failure alone does not rule out other azimuths.

For both matches we enclosed the solution in an interval narrower than 10⁻³⁰ and scaled the alternative gain to match the positive lamp. The vertical difference is initial minus alternative. Table values are rounded. At internal precision all relative four-light discrepancies were below 10⁻²⁵ and the original shader agreed to absolute error below 10⁻¹².

The [calculation](ring_pair.py) independently verifies each endpoint decision and each final bracket by rational enclosures. The exponents are 48 and 9/8, so repeated square roots and integer powers suffice. These examples concern a single synthetic site, exact exposure sharing and an invented shading response.

[Plan](RingPairPlan.md) · [Output](ring-pair.txt)

[Band separation](RingBands.md) tests the fifth lamp over all allowed azimuths with bounded measurement errors.

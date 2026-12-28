# An aggregate check can miss a broken upper bound

A test that only asks whether an interval contains the measured drift can pass even if the calculation is wrong. In a constructed 16-site field, the wrong upper bound failed on 14 sites while the aggregate still enclosed the answer. A second example passed at every site despite using the same incorrect formula. Testing the numerical endpoints themselves catches both faults.

This is a deliberate fault injection for the [transport certificate](Plan.md). The [reported storm results](Results.md) use the prescribed pointwise allowance throughout.

## Two orientations

Place two normals on one meridian at angles +a and −a from vertical. Move both by b, with a and b positive and a+b below a right angle. At some sites reverse the order of the two moved normals. Write c = cos b, h = 2 sin a and S = 4h². The transported chord is unchanged at ordinary sites and reversed at swapped sites. The transported arc distance at a swapped site is 4a.

The published squared upper endpoint is (E² + |E² − C²|) / cos² a, where E and C are fixed and transported chord distances. Drop the absolute value deliberately. In units of S / cos² a, the three relevant squared quantities become

| Site | Correct upper | Faulty upper | Measured arc squared |
|---|---:|---:|---:|
| Ordinary | 1−c | 1−c | 0 |
| Swapped | 1 | c | λ = (a / tan a)² |

For example, at a swapped site the fixed chords have angle π−b, giving E² = S(1+c)/2 and C² = S. A signed correction reduces the numerator to Sc instead of restoring S.

## How often must the local fault appear?

A swapped site violates the faulty bound precisely when λ > c. With swapped fraction p, squared RMS drift exceeds the faulty mean upper endpoint when

    p(λ−c) > (1−p)(1−c).

When λ > c this requires p > (1−c)/(1−c+λ−c). When λ ≤ c no mixture exposes the fault through enclosure alone. At equal proportions the faulty upper endpoint in the table's units is 1/2 and the measured value is λ/2, which is always smaller for positive a.

| sin a | cos b | λ | First failing count out of 16 |
|---:|---:|---:|---:|
| 0.5 | 0.8 | 0.8224670334 | 15 |
| 0.6 | 0.8 | 0.7361665369 | None |

For the first row the critical fraction is about 0.89901. Repeating each field over 164 identical artificial pairs exercises the original reduction with and without row 30. It adds no independent observations.

[Plan](TransportMaskPlan.md) · [All counts](transport-mask.txt) · [Two transport implementations](transport_mask.py) · [Independent decimal calculation](test_transport_mask.py). The check constructs the rotated endpoints directly and computes the opening angle by an alternating series. The result is a test of arithmetic and aggregation only.

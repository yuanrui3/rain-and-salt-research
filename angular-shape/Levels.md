# Can rounding hide a failure of the angular test?

At 12 bits, treating seven stored numbers as exact measurements rules out a response within 2% under the [endpoint derivative test](Origin.md). Allowing the unknown original readings to lie anywhere in their quantization bins changes the answer. A single admissible cubic can fit within 2% in both synthetic examples.

## Two meanings of a stored level

Use the same seven nodes and both curves from the endpoint example. The second adds x⁶/65536 to the first. Encode a value y by rounding Ny to the nearest integer k, ties to even, with N = 2^bits − 1. All codes are interior. For each code consider two questions.

* **Decoded value.** How closely can one curve fit the seven numbers k/N?
* **Bin.** What is the smallest tolerance compatible with some original values that could have produced the seven codes?

The table gives relative errors in percent. Each column refers to a single common curve with nonnegative first and fourth derivatives. The displayed precision is for reading only. A star marks an infimum excluded by the tie rule.

| Bits | First, decoded | First, bin | Second, decoded | Second, bin |
|---:|---:|---:|---:|---:|
| 8 | 2.699413 | 0 | 2.699413 | 0 |
| 10 | 2.699413 | 1.339286 | 2.699413 | 1.339286 |
| 12 | 2.333233 | 1.975292* | 2.328979 | 1.971053* |
| 16 | 2.470244 | 2.447843 | 2.465375 | 2.442975* |

The exact first curve requires about 2.474% before encoding. At eight bits a different curve with nonnegative coefficients can produce the very same codes. A zero in the bin column means the data cannot exclude such a curve. It does not recover the original response.

## Lower bounds and a common curve

Write [a,b] for the closed interval [(k−1/2)/N,(k+1/2)/N] or the singleton k/N. Apply the fractional tolerance t to the possible original reading. For t below one the permitted corrected value spans [a(1−t),b(1+t)]. For a signed inequality with weights w and required nonnegative sum, take z=b where w is positive and z=a where w is negative. The necessary tolerance is

    max(0, −sum(w z)) / sum(|w| z).

The [calculation](levels.py) checks all 20 endpoint inequalities and all 120 sampled divided differences separately. It also computes each bound by a Newton interpolation recurrence at 96 decimal digits. Every sampled bound is below 1% on decoded values and zero after allowing bins. Rounding alone can make the sampled inequalities appear violated, as the original readings satisfy them.

Across both curves, the numbers of endpoint inequalities strictly exceeding 1%, 2% and 5% are identical for each storage convention.

| Bits | Decoded counts | Bin counts |
|---:|---:|---:|
| 8 | 15, 10, 0 | 0, 0, 0 |
| 10 | 15, 10, 0 | 8, 0, 0 |
| 12 | 15, 8, 0 | 15, 0, 0 |
| 16 | 15, 9, 0 | 15, 9, 0 |

The strongest positive endpoint bound uses 0°, 30°, 90° and 180°, except in the 10-bit bin calculation where 60° replaces 30°. Counts are constraints sharing readings, not independent trials. The executable prints every maximizing subset for both families of inequalities.

Separate bounds do not establish simultaneous feasibility. As a follow-up, [construct a common cubic](common.py) through the four limiting corrected values at each positive maximum. The signs of the derivative weights require lower, upper, lower and upper endpoints respectively. At the zero bound, search vertices in the space of nonnegative constant, quadratic and cubic coefficients. In every case one polynomial with nonnegative coefficients satisfies all seven closed intervals. Thus the endpoint lower bound is sharp even if all positive-order derivatives must be nonnegative. No GGX fit is implied.

## Which endpoints can actually be recorded?

With ties to even, odd codes exclude both half-step endpoints. At a positive maximum the four supporting terms must each attain their individual maximum or the derivative inequality fails. For the 12-bit first curve the 30° code is odd. For the 12-bit second curve the 30° and 180° codes are odd. For the 16-bit second curve the 90° and 180° codes are odd. Those bounds cannot be attained with the stated tie rule.

Any strictly larger tolerance permits the same polynomial with preimages moved slightly inside the bins, since the readings are positive and the intervals expand in both directions. The check verifies this at an additional 10⁻⁸ of fractional tolerance. At all unstarred bounds it verifies actual code ownership directly. The experiment concerns uniform quantization of invented readings. No acquisition precision or measured snow response was inferred.

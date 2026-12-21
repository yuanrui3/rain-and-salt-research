# Does a 1% fit survive single-precision arithmetic?

**Yes for the sampled directions if the decoder uses the operations below.** The [search](LatticeResults.md) returned three binary16 tables. The closest any returned table came to its 1% limit was about 0.24 parts per million of a reading. Even that margin covers one correctly rounded binary32 addition. We can establish this from the [archived fractions](lattice.txt) without reading the scans again.

## What the decoder must do

Load the baseline b, gain g and sampled curve value q exactly into binary32. Form b + gq, either as one correctly rounded fused multiply-add or by multiplying and then adding in binary32. Use round to nearest. Assume finite nonnegative inputs and 0 ≤ q ≤ 1. Keep the result in binary32.

* A binary16 operand has at most 11 significant binary digits, including the leading bit. A product therefore needs at most 22. Binary32 provides 24.
* Every positive binary16 value is at least 2⁻²⁴. Every nonzero product here is at least 2⁻⁴⁸. No term exceeds 65504 and the sum cannot exceed 131008. All nonzero intermediates are in the normal range of binary32.
* The product is exact. Only the sum can round, so both evaluation paths agree. If the exact result is zero, zero is preserved.

Let y be a positive measurement and x the exact decoded value. For a reported upper bound e on |x−y|/y, we have x/y ≤ 1+e. The rounded sum differs from x by at most 2⁻²⁴ x. The triangle inequality gives a relative error bound of

    e + (1+e) 2⁻²⁴.

| Specimen | Largest error with exact arithmetic | Upper bound with binary32 |
|---|---:|---:|
| S1 | 0.999817222% | 0.999823242% |
| S2 | 0.999975922% | 0.999981942% |
| S3 | 0.999806067% | 0.999812087% |

Both columns round upward to nine decimal places in percent. The second column of numbers gives bounds, not measured errors. The [check](test_decode.py) compares the rational bounds directly with 1%.

## Why the output format matters

Take an invented reading of 0.990826, with b = 1, g = 3/4096 and q = 1. All three operands are exactly representable in binary16. The exact sum has 0.999814% relative error. Storing that sum in binary16 rounds it to 1 + 1/1024, giving 1.024455% error. Even an exact product cannot prevent this failure.

This example does not establish a failure on the measured samples. The guarantee ends at the binary32 result. It covers neither a later conversion to a half-precision render target nor filtering, interpolation, texture compression, tone mapping or intermediate truncation on a particular device.

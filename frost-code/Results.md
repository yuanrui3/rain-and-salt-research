# Six bits failed the endpoint test

The [planned test](Plan.md) required a roughness error and a normal chord error of at most 1/510 at each endpoint. This would bound the error in a signed difference by 1/255. On the registered neural patch, **all 218 frost indices needed separate bins**. No index storage was saved. The same result held for the analytic material. The test supplies a sufficient condition for preserving the difference. Its failure leaves the direct question open.

## What an extra bit buys

We minimized the number of consecutive bins with an integer reconstruction in each bin. Each index applies to the same 16 sites, with each site's coverage unchanged between the original and reconstructed versions. The table shows worst endpoint errors multiplied by 1,000. Each minimum count and width applies to both materials, optimized separately.

| Budget | Bins | Bits | Neural chord | Neural roughness | Analytic chord | Analytic roughness | Header bytes | First saving at N |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1/510 | 218 | 8 | 0.000000 | 0.000000 | 0.000000 | 0.000000 | 437 | Never |
| 1/255 | 73 | 7 | 0.584592 | 2.422180 | 0.594709 | 2.422430 | 147 | 1,184 |
| 2/255 | 32 | 5 | 1.744717 | 7.264298 | 1.776755 | 7.263753 | 65 | 176 |

The last column charges one explicit table shared by N readings and packs indices across byte boundaries. The eight-bit identity needs no table in practice. Omitting the identity table still gives no savings.

**Uniform bins reached the same minimum counts** under all three budgets. An agreed rule can therefore avoid storing a table here. At 73 bins, the first bin covers two inputs and each other bin covers three. In the neural material the maximum roughness error occurred when reconstructing index 217 as 216 at site 2. Site numbering starts at zero.

## Fixed-width controls

With equal-count bins, the following worst errors also use the factor of 1,000. Every nonidentity control passed the primary normal bound and failed the primary roughness bound. At six bits, even the looser 1/255 endpoint budget failed on roughness.

| Bits | Bins | Neural chord | Neural roughness | Analytic chord | Analytic roughness |
|---|---:|---:|---:|---:|---:|
| 5 | 32 | 1.739863 | 7.264298 | 1.772719 | 7.263753 |
| 6 | 64 | 1.143446 | 4.843634 | 1.167634 | 4.843701 |
| 7 | 128 | 0.583137 | 2.422180 | 0.593539 | 2.422430 |
| 8 | 218 | 0.000000 | 0.000000 | 0.000000 | 0.000000 |

## What the test covers

The [coverage argument](Coverage.md) places the maximum at full coverage. We checked five coverage levels numerically. Two readouts agreed on the feasibility of every input and reconstruction pair. Prefix and suffix programs agreed on the counts. [All rows and codes](results.txt) list the input, replacement and site for every maximum. The final three letters of a score row indicate which budgets passed, tightest first. A code entry gives the inclusive upper index followed by the reconstruction.

These are numerical results on a single synthetic patch and phase. The budgets have no perceptual calibration. No model, material texture or simulation state was removed. In the [two-state example](Methods.md), even three identical original bytes became different under the same subsequent weather.

Run `python frost-code/score.py` and `python frost-code/check_codes.py` from the repository root. See [methods and storage](Methods.md) for the tests of minimum counts and packed bytes.

# The lower weight gave identical material inputs across schedules

The [zero printed drift](RoundingTerms.md) on the original example was exact. At the lower training weight, moving the update left the coverage and frost bytes unchanged for each history. Both material outputs stayed fixed at every registered site. With continuous frost, the same schedules gave different outputs. Byte rounding hid the lower weight’s timing sensitivity in this example.

At the higher weight the coverage byte again stayed fixed. The frost byte changed in one of the two histories. Roughness and normal outputs each changed in one history, the contrasts changed and both RMS drifts exceeded 10⁻⁹. These observations held for both materials and both coverage sources.

## Where else did equality arise?

Each column counts pairs among 164, separately for each choice of material and channel. The counts agreed for roughness and normals under neural and analytic shading. Each row reads from left to right. Equal input bytes in both histories imply equal outputs, which imply equal contrasts. A small drift could also be unresolved without exact equality.

| Training weight | Coverage | Equal input bytes | Equal outputs | Equal contrasts | Drift at most 10⁻⁹ |
|---|---|---:|---:|---:|---:|
| Lower | Reference | 126 | 126 | 126 | 126 |
| Lower | Predicted | 110 | 112 | 112 | 112 |
| Higher | Reference | 116 | 116 | 116 | 116 |
| Higher | Predicted | 101 | 104 | 104 | 104 |

With predicted coverage, two additional pairs under the lower weight and three under the higher weight had unchanged outputs despite different inputs. No further pairs entered through cancellation of nonzero history changes or through the tie band. Those mechanisms remain possible in other data.

The [reader](rounding_codes.py) reconstructed the two input bytes, replayed the site fields and checked equality of contrasts using exact ratios of the stored binary values. Floating subtraction agreed on every equality decision. Exactness here refers to recorded synthetic values. It implies neither physical equivalence nor human visibility. See the [design](RoundingCodesPlan.md) and run `python -B penalties/test_rounding_codes.py` for the [controls](test_rounding_codes.py).

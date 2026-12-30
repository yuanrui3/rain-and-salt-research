# How sample storage changes a visibility check

A projection check can reject a measurement even in a static scene if the reference and recorded sample use different precision. We used the existing [pinhole reader](validate.py) with its original tolerances of one millionth of a pixel for image position and one millionth of a metre for axial depth. These are numerical fixture tolerances. No camera accuracy is implied.

## Continuous positions

Keep a 4096 × 2160 camera fixed with focal lengths 1024 pixels and principal point (2048,1024). Include a second, perfectly represented control anchor. Start at a horizontal pixel coordinate of 2^k and sample 32 equally spaced positions across the next binary32 spacing, including the left endpoint only. The spacing is 2^(k−23) pixels. Keep the other coordinate at 1024 and depth at 4 m. Round only the recorded position to nearest binary32, ties to even.

At k=0 through 4 all 32 positions passed. At k=5 only 17 passed. At k=11 only one passed. Position failure invalidates the whole packet, including the control. Even if each component differs by only 2^−20 pixels, the combined Euclidean error can exceed the threshold. Ordinary pixel centres at this resolution are exactly representable. This check concerns continuous coordinates between centres.

Keeping the original binary64 reading or splitting it into a binary32 high part and a separately stored binary32 residual recovered every point here. The split used the original high-precision value. Widening an already rounded number cannot restore the missing bits.

## Depth and alignment

The same sweep in axial metres on the optical axis gave 17 supported samples near 32 m and nine near 64 m. Unlike a pixel mismatch, a failed depth check left the control usable. We also compared three other storage conventions using the exact normalized coordinate q = (1/8 m)/z for a hypothetical infinite perspective camera. Decode to axial depth before testing. The first sweep concentrated points near powers of two, so we added a wider grid.

Take the midpoints of 128 equal subdivisions of [32,64) m. Add the listed fraction of one axial binary32 spacing to every midpoint. Entries count supported samples out of 128.

| Fraction | Binary32 z | Binary32 q | Binary32 1−q | Uniform 24-bit q | Uniform 24-bit 1−q |
|---:|---:|---:|---:|---:|---:|
| 0 | 128 | 70 | 0 | 4 | 4 |
| 11/32 | 0 | 64 | 1 | 0 | 0 |
| 16/32 | 0 | 62 | 3 | 0 | 0 |
| 31/32 | 128 | 66 | 1 | 0 | 0 |

The apparent winner changes with a small shift in test positions. These are constructed counts, not estimates for a renderer. For normalized binary32 q with relative error at most 2^−24, the inverse depth error is bounded by z/(2^24−1). For z up to 16 m this is below the tolerance in exact decoding. Direct binary32 z has at most half a spacing of error, below tolerance for 1 ≤ z < 32 m. These bounds omit projection arithmetic, raster sampling and geometric error.

## One rounding exception

With N = 2^24−1, rounding Nq and complementing the rounded N(1−q) normally give the same integer. At half-integers, ties to even select opposite neighbors because N is odd. At z = 68.25 m, Nq = 30727.5. The first rule gives 30728, the second 30727. Both reject this anchor, one as occluded and the other as a depth mismatch. An initial expectation of identical codes failed at this input. Four such changes of reason occurred across the wider test of seven distance ranges and four offsets.

The [check](test_storage_precision.py) compares the reader with rational calculations. It models one rounding step from ideal coordinates. Lock the depth convention and precision before capture, keep independent samples and test the intended distance range. Do not fill missing readings from the reference projection.

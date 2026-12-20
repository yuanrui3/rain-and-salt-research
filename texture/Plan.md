# Can a basis beat three stored frost maps when the clear surface is free?

Freeze this comparison before evaluating new phases. The [single-tile pilot](Pilot.md) used uncompressed channels and charged the three-key baseline for a spatially constant clear surface. Both choices may favour a basis.

## Inputs and controls

Use only the synthetic [ice reference](../materials/ice.py), scale 1, 128 × 128 texel centres and phases 72814 through 72821 inclusive. Exclude the pilot phase. Each phase is encoded separately. These are eight variations of the same equation. No field measurements or final storm groups are involved.

Sample normal X, normal Y and roughness at frost values i/15 for i from 0 through 15. All methods can use the exact constant clear vector (0,0,0.09). Use it implicitly only in the methods marked anchored. Keep key indices fixed across phases.

| Method | Stored maps | Weights | Bytes before padding |
|---|---|---:|---:|
| Full control | All 16 | 0 | 393,600 |
| Direct | Keys 0,7,15 | 0 | 73,800 |
| Anchored direct | Keys 5,10,15 | 0 | 73,800 |
| Centred basis | Mean and two directions | 32 | 73,864 |
| Anchored basis | Three directions around clear | 48 | 73,896 |

For a basis, flatten each state, subtract the mean or clear vector and take the leading right singular vectors by descending singular value. Make the largest absolute entry of each vector positive, breaking ties by earliest index, and adjust coefficient signs accordingly. Store the projections in binary16. Interpolate decoded keys or decoded coefficients linearly in frost. Use the constant clear offset for the anchored basis.

## Codec and accounting

Rescale each channel of each stored map separately to the unit interval using the stored float32 minimum and maximum. Clip after rescaling. For equal endpoints use zero codes and decode to the constant. Include the 24 bytes of endpoints per map. Use [this CPU encoder](blocks.py) for unsigned BC5 on the first two channels and BC4 on the third, with 24 bytes per 4 × 4 block, 24,576 bytes per map. Use ideal rational palette interpolation and double precision reconstruction. See [Microsoft's format guide](https://learn.microsoft.com/en-us/windows/win32/direct3d11/texture-block-compression-in-direct3d-11) and the [Khronos specification](https://registry.khronos.org/DataFormat/specs/1.4/dataformat.1.4.html). [Check the layout](test_blocks.py) before scoring.

Pad each small method to 73,896 bytes. Include all scales and coefficients in serialized little-endian payloads and score from those bytes. Dimensions, method and the fixed key schedules are known to the decoder. Report unpadded counts too. This compares base levels only. No prediction about packaged size, hardware sampling, memory consumption, mips or render time follows.

## Decision before scoring

Recover Z as the positive square root of max(0, 1 − X² − Y²) and normalize. Clamp roughness to [0,1]. Count out-of-disk and clamped samples before repair. Fail on nonfinite values. Score the fifteen exact half steps against direct evaluations of the equation. For each phase pool all its midpoint texels and compute the 95th percentile of normal angle in degrees and separately of absolute roughness error with linear percentile interpolation. Verify angles by both dot product and chord length.

The primary comparison is centred basis versus anchored direct. Require strictly lower values of **both** metrics in at least seven of eight phases and no increase in either worst phase p95 to recommend advancing the centred basis. A tie fails that phase. Otherwise retain anchored direct as the reference. Report all phases and all methods even if a secondary method wins. Also report endpoint errors at 0 and 1 separately, and p95 absolute error of successive changes in roughness and p95 norm of error in successive changes of unit normals over the sixteen keys. These checks cannot substitute for the primary criterion. No tuning on these phases.

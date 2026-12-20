# How much can three maps say about sixteen frost states?

On one synthetic ice tile, a mean and two basis maps gave **20% lower 95th percentile angular error and 59% lower 95th percentile roughness error** than three direct keys, at a cost of 88 extra bytes. Storing all sixteen keys gave lower errors than either. This is an exploratory comparison of raw arrays.

| Representation | Payload in bytes | Normal p95, degrees | Absolute roughness error p95 |
|---|---:|---:|---:|
| Sixteen keys | 1,048,576 | 0.22974 | 0.00154 |
| Four keys | 262,144 | 0.29514 | 0.00543 |
| Three keys | 196,608 | 0.37838 | 0.01211 |
| Mean plus two directions | 196,696 | 0.30143 | 0.00502 |
| Mean plus three directions | 262,272 | 0.27886 | 0.00391 |

Run `python texture/pilot.py` from the repository root. [All ranks](pilot.txt) include diminishing returns at the higher settings. The two-direction representation uses 81.24% fewer bytes than sixteen keys but more than triples roughness error at the reported percentile.

## What was counted

Use [procedural ice](../materials/ice.py), reference mode, phase seed 72813, unit scale and a 128 × 128 grid of texel centres. Sample 16 equally spaced frost values including 0 and 1. Direct keys store three signed normal components mapped to [0,1] and a roughness channel, each quantized to eight bits. The smaller direct sets use indices (0,5,10,15) or (0,7,15).

Flatten the sixteen maps into rows of length 65,536. Subtract the column mean and take a truncated singular value decomposition. Store the mean and each retained right singular vector as a signed eight-bit map with its own double precision maximum absolute value. Include the 16 half-precision coefficients per direction. For both methods interpolate linearly between keys or coefficients and normalize the resulting normals. Pool errors over texels and the fifteen intervening midpoints. Check angles independently by chord length.

The equation itself could be shipped instead. This exercise asks what happens if we need a baked representation. The calculation excludes mipmaps, container headers, package compression, filtering and GPU costs. One phase cannot establish visual equivalence or a game size reduction. The [next comparison](Plan.md) adds block coding and an implicit clear state.

This is ordinary matrix factorization and quantization. Arithmetic tensor geometry contributed no algorithm or measured savings here. Related approaches include [tensor trains for measured appearance](https://doi.org/10.2312/pg.20161329) and [neural material compression](https://research.nvidia.com/labs/rtr/neural_texture_compression/). We did not evaluate either.

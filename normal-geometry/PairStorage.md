# Keep the center and the difference when both normals matter

On these four synthetic fields, a paired code used **46 bits per ordered pair of normals** at the looser angle tolerance. Encoding the two endpoints independently took 56 bits with the same calibrated component range of ±0.075. Tightening the maximum angle tolerance tenfold reduced the advantage to 52 versus 56 bits. These are packed records for paired weather comparisons. The result says nothing about total installed game size. A [5° tilt](TileFrame.md) exceeded the narrow range. Encoding a local frame restored the saving but introduced jumps at frame boundaries.

## What must survive

Each pair contains the wet-first and dry-first normals at a site on one update schedule. We require both endpoints and the change in their difference when switching schedules. The [vector error](Depth.md) must be at most 10% of the original RMS drift in every field. Each decoded endpoint must fall within the specified angular tolerance. The same four training fields supplied both the range choices and the evaluation.

| Coordinate range | Peak angle | Paired bits | Independent bits | Paired bytes | Independent bytes |
|---|---:|---:|---:|---:|---:|
| ±1 | 0.01° | 52 | 72 | 34,112 | 47,232 |
| ±0.125 | 0.01° | 46 | 60 | 30,176 | 39,360 |
| ±0.075 | 0.01° | 46 | 56 | 30,176 | 36,736 |
| ±0.125 | 0.001° | 54 | 60 | 35,424 | 39,360 |
| ±0.075 | 0.001° | 52 | 56 | 34,112 | 36,736 |

Each field holds 5,248 pairs. Byte counts exclude headers, range metadata and alignment. These are minima over the tested widths. Both paired methods reached the same minimum, as did both independent methods. At ±1, using 12 bits per center coordinate and 13 per difference missed the angle tolerance. Reversing that allocation missed the drift tolerance. Independent endpoints at 17 bits per coordinate also failed the drift test.

## Two ways to use four coordinates

Store the horizontal components h of u−v at range ±1/32. For the first method store the slopes p of the sum u+v. Orthogonality gives the full chord d=(h,−p·h). The unit midpoint m is the normalized vector (p,1). Decode the two unit normals as

    √(1−‖d‖²/4) m ± d/2.

For the second method store the horizontal components of the arithmetic mean. Add and subtract h/2, then restore positive z separately on each endpoint. The controls encode horizontal components or slopes of each endpoint independently. All use a symmetric signed code with an exact zero. A pair outside the representable range needs a fallback. No such fallback is included in the byte counts.

The [initial plan](PairStoragePlan.md) used ±1 for centers and independent endpoints. The [second plan](RangePairPlan.md) narrowed both after observing a maximum absolute endpoint slope below .071. In the initial study 36 of 121 allocations passed for each paired method, and one of 11 for each independent method. See [initial scores](pair-storage.txt), [calibrated scores](range-pair.txt), [initial packed records](pair-pack.txt) and [calibrated records](range-pack.txt). The [initial sweep](pair_storage.py) and [range sweep](range_pair.py) have separate [scalar](pair_pack.py) and [mixed-width](range_pack.py) byte replays.

## If only the difference matters

The [contrast-only sweep](ContrastStoragePlan.md) reached the drift tolerance without clipping at 13–18 bits per component for ±1/32, and only at 18 for ±1. Neither ±2 nor ±1/64 passed at any tested width, even allowing clipping. Direct chords and ring projections gave the same passing widths. At 13 bits and ±1/32, direct encoding lost 6.76–8.79% of present chords. That record takes 39 bits compared with 108 for six 18-bit endpoint intensities. It discards both endpoint appearances. See [all results](contrast-storage.txt) and [calculation](contrast_storage.py).

# Two normal triples were enough at eight sites

Eight locations can recover the past shift with **14 signed readings per visit** on these four synthetic surfaces. Measure roughness at all eight sites and all three normal components at two of them. Measuring normals at just one site always failed. The same optimum applies when the decoder must recover the surface label as well. Allowing [individual components](SparseComponents.md) reduced the total from 14 to ten readings.

The [uniform comparison](PhaseChannels.md) required 32 readings at eight sites. If one more site is available, nine roughness differences alone still cost fewer readings. We count selected components before a loss. No compression or timing comparison follows from these numbers.

## Which sites?

The first optimum in index order for both tasks uses sites 0, 1, 2, 3, 4, 5, 13 and 15. Only sites 0 and 4 need normals in this design. A missing site takes all its readings with it.

Remove the normal triple at site 0 while keeping its roughness. On surface 102, shifts −15 and +15 can now give identical retained readings. Visit offsets 0, −1 and −2 and lose locations 15, 0 and 4 respectively. With the original design, the first visit already distinguishes the candidates despite any single loss. Site 15 differs in roughness and site 0 differs in its normal.

## Complete search

We checked every one of the 256 normal assignments on each of the 144 eight-site panels that could recover the shift with all components. Other eight-site panels cannot improve when components are removed. The joint task also requires shift recovery, so this covers both tasks. The surface label remains hidden throughout.

| Task | Normal triples | Designs | Distinct panels |
|---|---:|---:|---:|
| shift | 0 | 0 | 0 |
| shift | 1 | 0 | 0 |
| shift | 2 | 3 | 3 |
| shift | 3 | 35 | 12 |
| shift | 4 | 186 | 45 |
| shift | 5 | 550 | 105 |
| shift | 6 | 821 | 137 |
| shift | 7 | 566 | 144 |
| shift | 8 | 144 | 144 |
| joint | 0 | 0 | 0 |
| joint | 1 | 0 | 0 |
| joint | 2 | 2 | 2 |
| joint | 3 | 30 | 12 |
| joint | 4 | 175 | 44 |
| joint | 5 | 527 | 101 |
| joint | 6 | 788 | 132 |
| joint | 7 | 544 | 139 |
| joint | 8 | 139 | 139 |

Run `python -B contact/test_sparse_normals.py`. The [search](sparse_normals.py) checks candidate pairs that roughness alone cannot separate on a path. A normal at a site that already differs in roughness adds no protection against loss of that site at that visit. The [independent check](test_sparse_normals.py) reconstructs the shader, tests all 36,864 assignments in parallel as sets of designs and verifies the example by projection.

The [plan](SparseNormalsPlan.md) fixes the same 33 shifts, four phases and known walks with one possible site loss at each visit. The optimum requires roughness everywhere and allows normal triples as a unit. Choosing individual components or changing the design during a walk lies outside this result.

# Angular errors within stored normal codes

The [protocol](NormalCellsPlan.md) compares A (256 levels) with B (255 levels including zero). Angles are in milliradians. For each site we take the largest reconstruction error and the widest angle between inputs sharing a code. Each triple gives the minimum, median and maximum of those site values. The zero-input column gives the range.

| Decoder | Encoding | Reconstruction | Hidden angle | Zero input | Triples across sites | Pairs sharing a code | Constant sites |
|---|---|---|---|---|---:|---:|---:|
| neural | A | 5.545879 / 5.545879 / 5.715563 | 4.072442 / 8.158472 / 10.469356 | 5.545879 / 5.545879 | 134 | 173037 | 1 |
| neural | B | 4.072442 / 5.211950 / 5.503067 | 4.072442 / 8.081842 / 9.967025 | 0.000000 / 0.000000 | 136 | 142210 | 1 |
| analytic | A | 5.545879 / 5.545879 / 5.545879 | 5.880371 / 8.090595 / 10.661090 | 5.545879 / 5.545879 | 133 | 177516 | 1 |
| analytic | B | 4.478031 / 5.397269 / 5.558811 | 4.478031 / 8.005885 / 10.676162 | 0.000000 / 0.000000 | 136 | 130695 | 0 |

Each count below is out of 16 sites. The comparison uses the prespecified tolerance before rounding.

| Decoder | Lower reconstruction error with B | Hidden angle no worse with B | Both |
|---|---:|---:|---:|
| neural | 16 | 13 | 13 |
| analytic | 15 | 9 | 9 |

B met the primary criterion (13 of 16 neural sites). The comparison uses synthetic directions and does not measure perceptual quality.

Run `python contact/normal_cells_score.py` and then `python contact/normal_cells_audit.py` from the repository root.

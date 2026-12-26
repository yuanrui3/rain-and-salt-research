# Reconstructing the third component

The [protocol](TwoChannelPlan.md) compares C (512 bytes per site) with B (768 bytes) for 256 densely stored directions. These counts exclude roughness, decoding, padding and block compression. All angles below are in milliradians. Counts use unrounded values.

| Decoder | Allowed increase | Reconstruction passes | Hidden angle passes | Both out of 16 |
|---|---:|---:|---:|---:|
| neural | 0.1000000 | 16 | 16 | 16 |
| neural | 0.0000001 | 6 | 16 | 6 |
| analytic | 0.1000000 | 16 | 16 | 16 |
| analytic | 0.0000001 | 10 | 16 | 10 |

C met the primary criterion (16 of 16 neural sites). This synthetic comparison does not establish perceptual equivalence.

The first four numeric columns after site are C minus B. Rim and overshoot counts refer to C before projection. Sites start at zero.

| Decoder | Site | Peak error change | Hidden angle change | Code change | Shared pair change | Minimum z | Rim | Overshoot |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| neural | 0 | +0.035650 | +0.000000 | +0 | +0 | 0.999183904612 | 0 | 0 |
| neural | 1 | +0.000173 | +0.000000 | +0 | +0 | 0.999319661153 | 0 | 0 |
| neural | 2 | -0.007042 | +0.000000 | +0 | +0 | 0.998383151675 | 0 | 0 |
| neural | 3 | +0.004840 | +0.000000 | +0 | +0 | 0.998800893546 | 0 | 0 |
| neural | 4 | +0.008773 | +0.000000 | +0 | +0 | 0.998619708738 | 0 | 0 |
| neural | 5 | +0.000203 | +0.000000 | +0 | +0 | 0.999520403159 | 0 | 0 |
| neural | 6 | +0.000179 | +0.000000 | +0 | +0 | 0.999979684885 | 0 | 0 |
| neural | 7 | +0.000000 | +0.000000 | +0 | +0 | 0.999991707619 | 0 | 0 |
| neural | 8 | +0.001550 | +0.000000 | +0 | +0 | 0.999911104403 | 0 | 0 |
| neural | 9 | +0.030307 | +0.000000 | +0 | +0 | 0.997599315060 | 0 | 0 |
| neural | 10 | -0.009790 | +0.000000 | +0 | +0 | 0.998709171160 | 0 | 0 |
| neural | 11 | +0.057211 | +0.000000 | +0 | +0 | 0.996781408227 | 0 | 0 |
| neural | 12 | -0.001472 | +0.000000 | +0 | +0 | 0.997351228901 | 0 | 0 |
| neural | 13 | +0.032982 | +0.000000 | +0 | +0 | 0.996780748753 | 0 | 0 |
| neural | 14 | -0.042438 | +0.000000 | +0 | +0 | 0.996111564644 | 0 | 0 |
| neural | 15 | +0.000000 | +0.000000 | +0 | +0 | 0.999975833941 | 0 | 0 |
| analytic | 0 | +0.000000 | +0.000000 | +0 | +0 | 0.999228916457 | 0 | 0 |
| analytic | 1 | +0.000174 | +0.000000 | +0 | +0 | 0.999286368127 | 0 | 0 |
| analytic | 2 | +0.020569 | +0.000000 | +0 | +0 | 0.998417122989 | 0 | 0 |
| analytic | 3 | -0.000898 | +0.000000 | +0 | +0 | 0.998803275161 | 0 | 0 |
| analytic | 4 | +0.003041 | +0.000000 | +0 | +0 | 0.998575503018 | 0 | 0 |
| analytic | 5 | +0.000000 | +0.000000 | +0 | +0 | 0.999556961695 | 0 | 0 |
| analytic | 6 | +0.000188 | +0.000000 | +0 | +0 | 0.999973205631 | 0 | 0 |
| analytic | 7 | +0.000000 | +0.000000 | +0 | +0 | 0.999982710666 | 0 | 0 |
| analytic | 8 | -0.000185 | +0.000000 | +0 | +0 | 0.999926870767 | 0 | 0 |
| analytic | 9 | -0.000629 | +0.000000 | +0 | +0 | 0.997467643596 | 0 | 0 |
| analytic | 10 | -0.028037 | +0.000000 | +0 | +0 | 0.998817184621 | 0 | 0 |
| analytic | 11 | -0.027966 | +0.000000 | +0 | +0 | 0.996917635638 | 0 | 0 |
| analytic | 12 | -0.055687 | +0.000000 | +0 | +0 | 0.997328061310 | 0 | 0 |
| analytic | 13 | -0.057600 | +0.000000 | +0 | +0 | 0.996611808980 | 0 | 0 |
| analytic | 14 | -0.172235 | +0.000000 | +0 | +0 | 0.996213879847 | 0 | 0 |
| analytic | 15 | +0.000185 | +0.000000 | +0 | +0 | 0.999977982175 | 0 | 0 |

Run `python contact/two_channel_score.py` and `python contact/two_channel_audit.py` from the repository root.

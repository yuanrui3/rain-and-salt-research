# Frost rounding alone reproduced the joint reversal

We kept one [fold-balanced weighting](ReplayBalance.md) fixed and changed two storage decisions separately. With that weighting, rounding frost to 13 bits reversed both RMS rankings even with binary64 network and site arrays. Storing those arrays in binary32 while keeping frost continuous preserved both signs. At equal weights all four combinations gave positive gaps. Under the fixed weighting, [restoring one storm pair](ReplayRepair.md) can reverse the effect.

| Network and site storage | Frost | Normal gap | Roughness gap |
|---|---|---:|---:|
| binary64 | continuous | +0.22494236 | +0.52177961 |
| binary32 | continuous | +0.22494235 | +0.52177961 |
| binary64 | 13 bits | −0.04140336 | −0.27003177 |
| binary32 | 13 bits | −0.04140337 | −0.27003177 |

Entries are both minus main in millionths of RMS drift with the same weights for every row of the table. We selected the weights using the joint binary32 and 13-bit replay before running the other conditions. This isolates which operation suffices at a known point of disagreement. It does not estimate disagreement frequency.

The difference between the two frost effects under the two parameter formats was below 0.00000002 millionths in each channel. The test kept predicted coverage fixed and used binary64 arithmetic throughout. It gives no device-level precision guarantee. The [calculation](replay_source.py) reproduced the original four witness scores within 10⁻⁸ millionths, checked endpoint arrays within 10⁻¹² and checked the signs using squared contributions. See the [plan](ReplaySourcePlan.md) and [full scores](replay-source.txt), where zero frost bits denotes a continuous input.

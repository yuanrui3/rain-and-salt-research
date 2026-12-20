# Choosing blocks for changes missed the target

**Change won on five of eight tiles. The rule required seven and a lower pooled error.** The average error in the interaction between weather order and defrost fell at the original probes, but rose on every tile after averaging over all sixteen positions inside the sampled blocks. The comparison used the same encoded bytes at both sets of sites.

[Design published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/281a330a53881cf4c931f5fae320cb83fec4ab6a/selector/Plan.md) · [Reader and checks](Reader.md) · [All phase and position scores](scores.txt)

## What the selector actually stored

Each block chose between three frost maps plus known clear and a basis with three directions about clear. Level minimized the error in the key normals. Change minimized the error in the difference between successive keys. Neither saw the 512 training nights during encoding.

| Selector | Basis blocks across all tiles | Basis blocks among probes |
|---|---:|---:|
| Level | 4,122 / 8,192 | 257 / 512 |
| Change | 8,188 / 8,192 | 512 / 512 |

All four direct choices made by Change lay outside the sampled blocks. Moving a probe within a block leaves its selector bit fixed. That explains why Change reproduced the pure basis scores at every sampled position, including roughness. It does **not** establish equality on the full tiles. The two masks differed at 4,072 blocks overall and 255 in the sample.

## What the player action exposed

Compare 180 seconds idling with automatic defrost against parking, then subtract the cold-first effect from the rain-first effect. I measures squared error in this interaction. E averages squared errors at its four endpoints. Smaller values are better. For normals the distance is Euclidean in three dimensions. Entries below are means across tiles multiplied by one million. Bytes exclude padding to the common capacity of 74,096.

| Method | Bytes | Normal E | Normal I | Roughness E | Roughness I |
|---|---:|---:|---:|---:|---:|
| Direct | 73,800 | 3.038 | 3.408 | 5.616 | 8.152 |
| Basis | 73,896 | 3.396 | 2.812 | 4.975 | 4.068 |
| Level | 74,096 | 3.182 | 3.036 | 5.066 | 5.482 |
| Change | 74,096 | 3.396 | 2.812 | 4.975 | 4.068 |

For the original two-second replay, Change minus Level in normal I was −0.225 on that scale. At ten seconds it was −0.221, with five wins. For the two-second moving probes, it was +0.181 after averaging all sixteen positions within each tile, with zero wins. No normal or roughness repairs occurred. The [table](scores.txt) includes the six pair contributions summed as C, where I = 4E + C.

We retain the pure methods as controls. Change used 200 more bytes than the basis while giving the same sampled results. Level did worse than the pure basis on the primary normal interaction mean. No result justifies replacing both pure methods. The secondary reversal concerns which sites we scored. It cannot tell us what would happen if we moved the block boundaries or tested unseen storms. These are reused synthetic inputs, with no hardware or perceptual test.

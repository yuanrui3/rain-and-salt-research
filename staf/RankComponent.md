# Swapping one material output can create a tie

We fixed the observations and changed the decoder's templates. Instead of replacing the entire material, we took its normals and roughness from different sources. An opposing template could now fit some observations. **Every such observation also retained a correct explanation.** The strict decoder can abstain on a tie. We found no case where it would accept only the wrong order.

The table uses the known schedule and all possible surfaces and times. Each row has 480 generating candidates. A candidate counts as uncovered if at least one of its possible readings lacks a correct explanation. It counts as admitting a tie if at least one reading has both explanations. These need not be the same reading.

| Actual material | Output changed in templates | Uncovered | Admits a tie |
|---|---|---:|---:|
| Reference | Normal | 15 | 0 |
| Reference | Roughness | 13 | 76 |
| Reference | Both | 19 | 0 |
| Neural | Normal | 9 | 80 |
| Neural | Roughness | 18 | 0 |
| Neural | Both | 21 | 0 |

Both nonzero tie counts use **reference normals with neural roughness**. The reverse combination produces none. Even the coverage failures do not add. With reference observations, one candidate loses coverage only when both components change. Two lose it with a single change and regain it when both change. With neural observations those counts are two and three.

We checked every opposing intersection for points outside the correct template union using two containment methods. With both surface and time supplied, only one candidate per actual material admits a tie. All nominal unit-gain observations remain covered in each comparison.

The [report](rank-component.txt) uses 0 for reference and 1 for neural observations. The change index adds one for a normal change and two for a roughness change. The eight pattern counts use one bit each for failures with normal alone, roughness alone and both, in that order from the least significant bit. The [plan](RankComponentPlan.md) and [code](rank_component.py) use artificial combinations of two existing outputs. They give no reason to rank renderers by realism.

[Where do the hybrid ties come from?](RankHybrid.md)

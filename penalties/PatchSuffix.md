# One extra bit if the old joint label must stay intact

The [paired label](PatchRefinement.md) fits in the width of either original joint label if the encoder may reassign identities. Suppose the original label must stay unchanged. How much information should we save alongside it while the starting state is still known?

On the phase-100 sweep, **23 of 47,628 reference joint labels** each corresponded to two neural sequences. The other 47,605 each gave a unique answer. In reverse, 11 of 47,640 neural labels each corresponded to two reference sequences and the remaining 47,629 each gave a unique answer. A one-bit suffix is necessary and sufficient in the worst case. If length can depend on the old label, the decoder already knows which classes need the bit. An old save containing only an ambiguous label cannot supply that bit after the fact. Allowing [one level of target error](PatchRadius.md) removed the need for extra bits on these queries.

| Original label | Split classes on grid | Split classes on sweep | Most alternatives on sweep | Worst suffix bits on sweep |
|---|---:|---:|---:|---:|
| Reference roughness | 14 | 23 | 2 | 1 |
| Neural roughness | 8 | 11 | 2 | 1 |
| Reference normals | 5,679 | 6,405 | 9 | 4 |
| Neural normals | 5,030 | 5,718 | 6 | 3 |
| Reference joint | 14 | 23 | 2 | 1 |
| Neural joint | 8 | 11 | 2 | 1 |

## Why counting the splits suffices

Within one family, fix an old identity. If it contains m distinct target sequences, a suffix must distinguish all m. Conversely number these targets locally from zero. The old identity selects the dictionary, so different old identities may reuse the same suffixes. The largest m determines the fixed width, the bit length of m−1. A single class of nine possible targets therefore needs four bits even if most classes are unambiguous.

For each sample and channel the table sums class counts across 26 known families. It counts each distinct old sequence once per family, regardless of how many states produced it. These ratios do not estimate how often a player would encounter ambiguity. The result assumes free dictionaries and the same synthetic weather, sites, phase and minute queries. It provides no guarantee for a third material or another forecast.

[Plan](PatchSuffixPlan.md) · [Encoder and round trip](patch_suffix.py) · [Scalar run check](test_patch_suffix.py) · [Complete histograms](patch-suffix.txt). Each histogram entry gives number of alternatives followed by number of old classes. For each family the sum of multiplicities must recover the paired count. The independent check uses the verified monotonicity of the individual byte components.

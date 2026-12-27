# When three readings at one centre beat sixteen simultaneous readings

On the [uniform frost patch](Codes.md), the current roughness and normal bytes together produced 217 distinct signatures from 218 frost codes in each material. One pair of codes remained tied even using all 16 centres. Allow three synthetic readings instead, at the current frost code and after separately applying −1 and +1 with clipping. At **11 of the 16 centres**, the three roughness bytes alone uniquely identified all 218 codes in each material, with the same centres working for both. This is a controlled query of a known material. [Independent errors](PatchNoise.md) defeat exact recovery even on the full patch. With [shared offsets](PatchBias.md), recovery depends on how many centres are available. It requires access to the two alternative states.

| Channel | Readings per centre | Full signatures, neural / reference | Smallest shared set of centres |
|---|---:|---:|---:|
| Roughness | 1 | 216 / 216 | 5 |
| Roughness | 3 | 218 / 218 | 1 |
| Normal | 1 | 83 / 80 | 16 |
| Normal | 3 | 170 / 162 | 14 |
| Joint | 1 | 217 / 217 | 5 |
| Joint | 3 | 218 / 218 | 1 |

A shared set must preserve every distinction that the full patch makes within each material. The decoder knows the material. For current joint labels there was only one shared optimum, centres 0, 2, 7, 10 and 13. The lexicographically first reference optimum was equally small but lost five additional code pairs when used with the neural material. For the three normal readings even the complete patch left 168 neural and 180 reference code pairs tied.

## Checks and interpretation

For each centre mark every unordered code pair it separates. Choose a smallest set whose union matches the union across all centres. To check this computation independently, count pairs by the exact set of centres where they agree. Summing over supersets gives the collision count for each of 65,536 possible selections. Subtract the full-patch count before combining the two materials. A zero sum of the two nonnegative losses certifies a shared solution.

This [fixed test](PatchReadPlan.md) uses phase zero, fixed coverage, byte quantization and a single code shared across space. The [single-site continuation study](../contact/LabelFuture.md) uses different phases, sites and code range. Reading alternatives can help identify an unknown code, while supporting all those alternatives can make an archive larger. These measurements establish neither noise robustness nor a method for extracting frost from ordinary images.

[Search](patch_read.py) · [Scalar and subset checks](test_patch_read.py) · [Results](patch-read.txt)

A heading pairs a channel with 0 for current only or 1 for the three readings. Each row lists the material, minimum size, number of optima and first optimum. Single-material rows also give full signature count, tied pair count and additional pairs lost on transfer to the other material.

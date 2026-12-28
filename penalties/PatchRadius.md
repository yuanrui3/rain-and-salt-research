# Nine different normal sequences can fit within one level of error

An old reference normal identity can leave [nine possible neural sequences](PatchSuffix.md). Exact recovery then needs four extra bits in the worst case if the old identity is kept intact. With one byte level of allowed error per component, **no extra bits were needed** for the same transfer. Choosing the lowest-rime member of each old class achieved this bound in both directions for all three channel choices.

## What the decoder sees

The decoder receives the exact old sequence identity and knows the family and the fixed dictionary of initial states. It must predict the corresponding channels of the other material at all 16 centres and 184 minutes. Roughness uses one byte and a normal uses three component bytes. A joint identity contains all four. These are time sequences, so a single frame cannot substitute for the old identity.

For each old class take the largest absolute byte difference across any two target sequences at any one coordinate. Call this diameter D. Any single integer prediction must miss at least one endpoint by at least half D rounded up. Taking an integer midpoint at each coordinate attains the bound. A simulator restart has less freedom, since all its predictions come from one state. Its error can still be at most D if the state belongs to the class.

## How large were the disagreements?

Every ambiguous class had diameter exactly one on both the [original grid and the rational sweep](PatchFill.md). Several target sequences can fit because different coordinates can change. For example, three two-coordinate predictions (0,0), (0,1) and (1,1) differ while each coordinate spans only one level. An integer prediction cannot make the worst error smaller than one on such a class.

| Old identity | Ambiguous grid classes | Ambiguous sweep classes | Largest diameter |
|---|---:|---:|---:|
| Reference roughness | 14 | 23 | 1 |
| Neural roughness | 8 | 11 | 1 |
| Reference normals | 5,679 | 6,405 | 1 |
| Neural normals | 5,030 | 5,718 | 1 |
| Reference joint | 14 | 23 | 1 |
| Neural joint | 8 | 11 | 1 |

The result is conditional on free dictionaries, known families, the two phase-100 materials and the specified queries. A one-level component bound gives no visibility guarantee. Another forecast could separate initial states that these queries keep close. A [phase check](PatchRadiusPhase.md) changes the target material pattern while preserving the old identities.

[Plan](PatchRadiusPlan.md) · [Class ranges](patch_radius.py) · [Independent scalar check](test_patch_radius.py) · [Full counts](patch-radius.txt). The first calculation groups every member by its old identity. The check verifies monotonicity of each component, rebuilds the old runs and compares their two endpoints using scalar material formulas. It also checks the class totals against the suffix experiment.

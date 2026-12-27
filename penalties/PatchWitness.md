# Identical heat and packed surface, 34 levels apart after a restart

The [restart comparison](PatchMemory.md) tested one way of inferring rime from a frost byte. Could a better decoder always succeed? We constructed two allowed starting states with the same exact heat, all three packed surface bytes, the same initial roughness probes and the same subsequent weather. At minute 88 the two roughness bytes at centre 4 were **64 and 98** in both the analytic and learned materials.

| Field | First state | Second state |
|---|---:|---:|
| Initial signed heat (mm ice equivalent) | −0.10271484126038857 | −0.10271484126038857 |
| Initial rime fraction | 0.19493400473029679 | 0.58475623712520031 |
| Coverage, depth and frost bytes | 5, 3, 1 | 5, 3, 1 |
| Roughness byte at minute 88 | 64 | 98 |

This example uses branch index 22 and zero-based centre numbering. A decoder seeing only those common inputs can give just one prediction. At least one error must reach **17 byte levels**. An integer midpoint attains this radius for that output. This concerns the worst case without access to earlier history. The constructed alternatives satisfy the simulator's input constraints. Their occurrence in the weather generator has not been established.

## Finite family and upper bound

For each of the 26 original branch starts, keep heat fixed. Include the original rime. On ice, include every multiple of 1/65,535 in [0,1] that preserves the packed bytes. On liquid water only zero is allowed. Family sizes ranged from 1 to 25,549 with a median of 3,509. All 21 nonsingleton families produced at least two distinct future sequences for each material. The five singleton families were unambiguous.

The constructed cold night keeps the initially frozen branches frozen. Heat evolves independently of rime. At each fixed time rime is affine in its initial value with positive coefficient exp(−kt), where k is the relaxation rate. Multiplication by a fixed nonnegative depth factor and nearest-byte rounding preserve order. For every centre, direct evaluation of all 218 codes confirmed increasing unrounded roughness under unit coverage. The gate scales the change from the common base by a nonnegative factor. Thus the minimum and maximum allowed initial rime bracket every future roughness byte at each site and minute.

Over all families and all sampled outputs the largest interval width was 34. Predicting each interval's integer midpoint bounds the error by 17. This establishes the minimax value on the finite family for predictions that need not form a physical trajectory. The earlier inverse's maximum error of 14 was measured on the original 26 states alone. It supplies no bound for these extra alternatives. A [conditional coding experiment](PatchBits.md) measures the cost of tightening the error bound.

## Verification

The [independent calculation](test_patch_witness.py) locates each interval by binary search, verifies its initial readings, propagates both endpoints minute by minute and checks the radius directly. The primary calculation enumerates every candidate for initial packing and evaluates both bounding trajectories using the continuous solution from time zero.

[Plan](PatchWitnessPlan.md) · [Calculation](patch_witness.py) · [Results](patch-witness.txt)

The first row gives minimum, median and maximum candidate counts and number of nonsingletons. Each material row gives minimum adjacent roughness increment, counts with variable and constant future sequences, maximum range, integer radius and original inverse error. Each witness row lists branch, minute, centre, heat, rime endpoints, packed bytes and two output bytes. The guarantee is limited to this synthetic fixture and the specified times and sites.

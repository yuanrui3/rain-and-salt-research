# Which blocks should store changes instead of selected frost maps?

The [earlier comparison](../texture/InteractionResults.md) found that a code good at preserving small changes can still miss the combined effect of weather order and a defrost action. A [geometric check](../rainfall-memory/Normals.md) explains why preserving the distribution of normals need not preserve change at each site. We ask whether choosing how to encode each block using **registered differences between neighbouring keys** transfers to this four-state effect better than choosing on endpoint error.

Publish this protocol and pass the reader checks before computing selector scores. This is exploratory reuse of inspected synthetic inputs. There are no new independent tiles, nights or physical measurements.

## Encode without using action examples

Use all eight phases, sites at every texel centre, original block origin, scale 1, clear value, sixteen frost keys and exact source equation of the [fixed texture comparison](../texture/Plan.md). Encode both the anchored direct method and anchored basis using the existing routines once per phase. Freeze both encodings before selecting. No block-specific basis fit. For each 4 × 4 block choose one method for all sixteen keys and all three stored channels.

Compare two selectors on the reconstructed unit normals at the keys. At site i and key j write eᵢⱼ for the decoded unit normal minus the reference unit normal. Use equal projected weights. Never evaluate a candidate on the action histories to choose a bit.

* **Level** minimizes the mean squared length of e over sixteen sites and sixteen keys.
* **Change** minimizes the mean squared length of eᵢ,ⱼ₊₁ − eᵢⱼ over sixteen sites and fifteen successive key pairs.

Select basis only when it lowers this mean by more than 10⁻¹² in unscaled units. Otherwise use direct. Apply the same bit to roughness. Include pure direct and pure basis as controls. Report the count of basis blocks and the number of bits differing between selectors for each tile. If they agree everywhere, retain the tie. Do not introduce a second rule after inspection.

## Count and read the bytes

Each mixed stream has 74,096 bytes for one 128 × 128 phase. First store the three direct and then the three basis range headers in original map order (6 × 24 bytes). Follow with the 96 coefficient bytes and 128 selector bytes. Blocks go in row-major order, column changing fastest. The earliest selector occupies the least significant bit of the first byte. Zero selects direct, one selects basis. For each block write the three selected 24-byte records in map order. Each record concatenates the 16 XY bytes and eight roughness bytes at the same index. The original encoder stores these in separate planes, so a contiguous 24-byte slice of its data is incorrect. This gives 73,728 block bytes. Keep the existing small streams as controls, reporting both meaningful bytes and zero padding to the common capacity. A selector costs 200 bytes more than the earlier padded basis stream. Count the mixed payload even when every choice is identical.

Read predictions from the mixed stream alone. The original streams may be used only in the independent check and for pure controls after serialization. Assume fixed method, dimensions, keys and clear value known to the reader. Test logical texel-centre access only. Sampling across a selector boundary would require decoding before spatial filtering. No hardware, package-size, throughput or visibility inference.

## Primary test and stopping rules

Reuse the original 512 training nights, two-second replay, 64 fixed sites, branch ordering and signs from the [interaction protocol](../texture/InteractionPlan.md). Use its exact endpoint states, interpolation before Z reconstruction, clamps, coverage, reference and definitions of E, I and C. Score the signed interaction at each matched site before averaging. Do not pool the normal maps before differencing. A phase contributes one comparison. No new weather simulations or fitting.

The primary comparison is Change minus Level on normal interaction loss I. Require a decrease exceeding 10⁻¹² both in the equally weighted phase mean and in at least seven of eight phases. Report the full table regardless of result. Separately report comparisons with each pure control, all endpoint and cross terms, roughness and counts of repaired values. A selector worse than a pure control on mean I cannot support a recommendation to replace both pure controls.

Repeat as sensitivity checks at ten seconds and for the two-second fixed-block, moving-site grid of the [alignment study](../texture/OffsetPlan.md), averaging all sixteen offsets within each phase. Include every offset. These views share inputs. They cannot overturn a failed primary comparison.

First verify length, field order, selector order, block position, invalid ranges and nonfinite coefficients, truncated or extended streams, and all-zero, all-one, checkerboard and isolated-bit cases on invented arrays. Independently decode the two pure streams and gather their assigned texels. Check against the mixed reader at every key and midpoint. After the reader controls pass, recompute the bit choices independently by explicit loops over blocks using the key errors from the pure readers. Compare each selector's sampled basis fraction with its full-tile fraction to expose probe imbalance. Require exact selector agreement and absolute numeric agreement to 10⁻¹². Reproduce the prior pure controls and verify I = 4E + C. Withhold comparisons on any failure. Keep the earlier five-of-eight result unchanged.

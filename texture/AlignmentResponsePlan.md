# Does the compact defrost response survive every block origin?

The [original corner](ResponseResults.md) favored the compact representation on pooled two-second normal response at equal weights. Its [order breakdown](OrderWeights.md) showed worse pooled performance after cold first. We already know the [endpoint and interaction checks](OffsetResults.md) at all origins. They do not directly score the within-order response. This follow-up is a sensitivity analysis on reused synthetic data. Leave all previous decisions intact. Publish this plan and the constructed tests before scoring any additional origin.

## Primary comparison

Keep every physical site fixed. Use only the two-second normal replay from the [response protocol](ResponsePlan.md). Use all 512 training nights, 64 registered sites per tile, all eight tiles and both branches of each order including clear states. Hold the target, input frost, basis, scaling, projection and global map data fixed. Place each probe at each of the 16 local positions of a 4 × 4 compression block by changing only the block origin as in the fixed-site arm of the [alignment protocol](OffsetPlan.md). No site moves and no origin is selected.

For each tile and origin form the mean squared error of the predicted idling-minus-parked normal change, separately for rain first and cold first. Use squared vector lengths before averaging. Weight sites and nights equally within tile and tiles equally within origin. Let r and c be those pooled errors for the compact method minus those for the full method, respectively. The intervention includes automatic defrost. For rain-first weight p, use D(p) = p r + (1−p)c, in unscaled squared units. Use ε = 10⁻¹². Lower means strictly below −ε, higher strictly above ε, otherwise tied.

**Primary question.** Is D(1/2) lower at all 16 origins? Report the largest D(1/2), its positions, and the counts lower, tied and higher. A tie at any origin prevents a positive answer. Require no tile vote. Report all tile and origin differences for both orders and the equal mixture, and the average over origins separately.

## Secondary calculation

For every p in [0,1], ask where all origins give lower error and where all give higher error. Intersect the strict half intervals using the [rational calculation](alignment_interval.py). Keep open boundaries explicit, include 0 or 1 only if eligible and report empty sets. Use exact ratios of saved decimal differences at full round-trip precision. The complement can include ties or conflicting preferences. Report counts separately at p = 0, 0.30, 0.50 and 1. The original zero crossing, the choice of 30% and the equal-weight result are already known at one origin. No frequency, significance or perceptual claim follows.

## Checks before interpreting

1. Use the original branch labels and verify against the labeled input records. Compare gathered blocks with the independent full-map shift and inverse shift. Keep coefficients and basis fixed. Require agreement at every site and preserve all repair counts. Check invariance of the uncompressed control at fixed sites.
2. Compare squared changes to the expanded four-endpoint calculation per method and tile. Verify the archived two-second normal losses at the original corner and the archived fixed-site endpoint and interaction differences at every origin and tile. Require all 128 tile-origin pairs exactly once. Require absolute agreement within ε and identical decisions at all four listed weights on both paths.
3. For the secondary intervals independently enumerate threshold points and test the boundaries and every intervening segment. Check the [constructed cases](test_alignment_interval.py) first. Use the primary saved numbers for the interval calculation. Repeat the complete score and require identical reports before release. If any gate fails, preserve the failure and withhold rankings.

These offsets share the same histories, tiles and samples. They cannot serve as independent replications. No new training, holdout evaluation or choice among material models is involved.

## Reproduction before scoring

The [implementation](aligned_response.py) evaluates both reconstruction paths. The [exporter](alignment_summary.py) writes the individual differences and exact weight intervals. A [second calculation](check_alignment.py) locates the thresholds by enumerating segments. These scripts are included before any additional origin is scored. The reproduction suite runs only the constructed checks for this question.

The [palette test](test_aligned_response.py) uses invented asymmetric surfaces and swaps two positions to test registration. The [summary test](test_alignment_summary.py) covers both directions, a single tie, mixed preferences and a crossing. The [pipeline test](test_aligned_pipeline.py) supplies 512 invented nights, reuses one synthetic tile to check the eight phase slots and rejects an incorrect repair total and a double branch reversal. No archived outcomes enter these fixtures.

For exact secondary intervals use the two order-specific differences from the pooled row at each origin. Export them with 17 digits after the decimal point in scientific notation. The largest equal-weight difference uses their exact half-sum. Report every position attaining that maximum exactly. The tie tolerance applies to preference relative to zero. For all channels the repair counters retain both normal projection and roughness clipping events, although the comparison scores normals only.

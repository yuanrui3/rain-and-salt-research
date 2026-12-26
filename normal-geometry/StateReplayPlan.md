# Does replaying the material inputs preserve schedule drift?

The [storm storage comparison](StorageResults.md) found large drift error after rounding each normal. Here the decoder reruns at read time. Freeze before evaluating any packed input replay on storm fields. This retrospective test uses the same 164 inspected pairs and fixed network. It does not open a new evaluation group.

## What is shared

In [the existing pipeline](../spill/ranking_inputs.py), all 16 fixed sites in one cell receive the same frost input f and support g. Their coordinates and phase 100 differ from a general texture atlas and remain fixed. Support comes from a **reference** byte j via smoothstep of (j/255 − 0.04)/0.90. It is supplied to both arms and schedules. Keep that privilege explicit. Reusing the reference byte is an information control. It does not solve how an engine would predict coverage.

Compare these fixed records per cell, always carrying support even when duplicated.

* G8 stores frost rounded to 8 bits and the final support g rounded to 8 bits.
* J8 stores the same frost byte and the original support source byte j.
* J16 stores frost rounded to 16 bits and j, for a three-byte sensitivity.

Round unit inputs to nearest with half ties upward using exact binary64 ratios. Decode by dividing by 255 or 65535. Use the existing packed frost as input for the byte-frost comparison. Quantize the original continuous frost for the continuous comparison. Check the latter 8-bit codes against the legacy byte frost and report any mismatches without replacing them. Reconstruct j directly from the original reference packing, never by inverting g. Check the reconstructed g against both numerical paths within 10⁻¹² before scoring. For both the observed distinct j values and all 256 possibilities, count how many source values share a rounded g code with another value. Among colliding unordered pairs, count exact support plateaus separately from distinct g values mapped to one byte.

Serialize the frost code most significant byte first, followed by one support byte. Verify exact round trips. All four cells occupy 8 bytes for G8 or J8 and 12 for J16. The earlier per-site representation used 128 bytes for four cells of 16 two-byte directions. This comparison excludes the shared model, geometry, UVs, phase, decoder operations, support generation and indexing. The input records do not suffice to resume the physical simulation.

## Reference and outcomes

Use both original reconstruction paths, fixed arms and groups in the [storm protocol](StoragePlan.md). Decode and replay each cell independently at all sites. Reuse the same signed changes, 45° lamp cone, eight-lamp checks and 10⁻¹² tolerances. For each arm, precision, format, group and path report RMS drift of the original and replayed normal responses and RMS error of their signed difference. Repeat for roughness directly, without lamp projection. Include all pair-sites. Report values and higher-minus-lower gaps in millionths to six decimals. Classify both gaps by the same 10⁻¹⁰ rule before rounding. Report decision and packed record disagreements across paths. Use the first path as primary.

The byte-frost J8 and J16 records should reproduce their original fields by construction. Require maximum absolute component errors at most 10⁻¹² for both normals and roughness and report the maxima. Treat this as a validity check. Independently recompute the material with the two original evaluators and verify every component on identical decoded inputs. Stop on failure.

The primary empirical question is whether **G8 with byte frost on all pairs** preserves both original strict increases and keeps error RMS below original drift RMS by more than 10⁻¹² in both arms and channels. Report each condition and the joint decision. Keep misses, both remaining record choices, continuous frost and omission of pair 30 at scoring only. This measures reconstruction of the original schedule response, without asserting physical accuracy or rendering speed.

Run `python normal-geometry/test_state_replay.py` for invented records, exact rounding, support plateaus and distinct support collisions.

# Can a normal-map encoder anticipate spatial averaging without seeing any lamps?

The [error decomposition](CoherenceResults.md) found that products between neighbours could reverse an ordering that looked favourable at the centre. Here we change actual bytes. Can choosing among the same eight scalar palette entries with awareness of a footprint improve the decoded lighting response?

Use the same 8 second synthetic stamp and the original Linear payload at all 16 origins, for analytic, table and neural materials separately. Keep exact roughness at evaluation. Use each uncompressed material as its own target. This retrospective experiment reuses inspected surfaces and lights. It has no blind generalization claim.

## One offline pass

Keep the original 672 bytes, the mean texture, the four channel ranges on the two textures and every scalar block endpoint fixed. Only selectors for real sites in the signed half-difference texture may change. Keep the unused padded selectors as written. Decode with the existing CPU reader and the original crop. Do not use lamp directions, views, roughness or light errors to choose selectors.

At each site form the marked minus unmarked **3D unit normal difference** and subtract the uncompressed difference. Call the resulting matrix E. Let W be the [5 mm spatial average](CoherencePlan.md) over 165 centres, with all 221 sites eligible. Score the sum of squared vector lengths after averaging, divided by 165. This is a geometric proxy. Actual lighting still shades before averaging.

* **Original** keeps all selectors.
* **Site** uses only the diagonal of WᵀW. This preserves the footprint's site weights while dropping all signed interaction terms.
* **Area** uses all of WᵀW.

Start Site and Area independently from Original. Visit the first channel then the second, each in increasing site index (13x + y). Visit each real selector once. Try all eight indices with the other channel fixed. Exclude a candidate if either normal leaves the upper hemisphere. Given G = WᵀW / 165 or its diagonal and a proposed row increment d at i, the change in the objective is

    2 d · (G E)ᵢ + Gᵢᵢ ‖d‖².

Choose the smallest index attaining the computed minimum. Keep the original selector at this site unless the chosen change is below −1e−18. Later sites see earlier changes. No iteration to convergence, origin selection, changes to the decoder or additional runtime information.

## Tests

The primary comparison is **Area against both Original and Site**, at the original corner on the analytic stamp. Require strictly lower 5 mm response RMS in each of the two lamp groups against both controls, with the earlier absolute 1e−12 tolerance. Any tie fails. Report both comparisons at all origins, separately by material and group, including ties. Also report centre performance, normal response RMS before and after averaging, endpoint normal RMS and changed selector counts. Count instances where a footprint win accompanies a centre loss. Leave the original Linear versus Chart failure intact. Additional CPU work at encoding is unpriced. No claim about device speed, installed game size or visible quality.

Reproduce all Original lighting errors from [the block archive](block.txt) within 1e−12. Verify all payloads using the independent reader, verify footprint quadrature and check that only permitted index bits change. Recompute the objective from decoded stream values and compare to accumulated changes within 1e−14. Test the update formula against all candidate losses on invented residuals, include constant fields, clipped candidates, block corners and byte crossings. On any mismatch withhold conclusions.

Run `python -B hodge/test_refine.py` on fixtures. Only after publication run `python -B hodge/refine_score.py`.

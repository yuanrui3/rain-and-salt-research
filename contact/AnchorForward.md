# Even all 17 calibration levels can leave two sites indistinguishable

We carried the [previously selected calibration lists](AnchorPhase.md) forward to phase seeds 133–260. The neural list succeeded on 121 of 128 phases, and the analytic list on 115. **Even reading every calibration level failed on neural phase 251 and analytic phases 142 and 251.** With a reliable three-bit site label, every phase passed for both materials.

| Fixed calibration | Neural phases passing | Analytic phases passing | Neural maximum conflicts left | Analytic maximum |
|---|---:|---:|---:|---:|
| Levels 5 and 13 | 2 | 4 | 13 | 13 |
| Material-specific list | 121 | 115 | 1 | 2 |
| Union of both lists | 121 | 118 | 1 | 1 |
| All 17 levels | 127 | 126 | 1 | 1 |

The neural list uses 6, 8, 9, 10 and 16. The analytic list uses 6, 8, 10 and 15. Compared with levels 5 and 13, the material-specific lists reduced residual conflicts on 126 neural and 124 analytic phases, tying on the others. The union helped on four analytic phases and tied everywhere else. The median residual count fell from four to zero in both materials.

## A limit of adaptive calibration

At neural phase 251, sites 159 and 161 share a neighborhood centered at 160. Their eight-bit roughness codes differ by at most two at **every** calibration level. Site 159 at target level 9 gives 64. Site 161 at level 8 gives 62. Both permit 63 under one-code error.

For each requested calibration level the two intervals share an integer. An adversary can return that same value in both cases, even on repeated requests. A decoder that chooses its next level from earlier answers can therefore receive identical transcripts throughout. No sequence restricted to these 17 calibration levels guarantees the correct target under this error model. This argument also applies to the analytic failures. It assumes one fixed site per case, not an adversary moving between sites.

All 221 sites remained individually distinguishable in every phase. Both evaluators produced identical rounded codes. An independent enumeration checked every phase and the explicit common transcripts. These are deterministic synthetic instances, with known phase and independent bounded errors. The [action effects](AnchorAction.md) differ across indistinguishable cases. Both [error assumptions](AnchorBias.md) and [reading order](AnchorOrder.md) matter. They do not measure real sensor noise or imply that registration is available for free.

See the [fixed protocol](AnchorForwardPlan.md), [sweep](anchor_forward.py), [independent check](test_anchor_forward.py) and [complete transcripts](anchor-forward.txt).

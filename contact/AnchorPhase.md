# The calibration pair rarely transferred

Levels 5 and 13 resolved every local ambiguity on [phase 100](ProbeAnchor.md). Holding those levels fixed across 32 additional phase seeds gave complete recovery on **two of 32 neural surfaces** (103 and 120) and **zero of 32 analytic surfaces**. The decoder knew the phase in each case. The five-label coordinate rule succeeded on all 33 phases for both materials.

| Material | Worst phase | Conflicting site pairs left there | Smallest calibration list across all 33 phases |
|---|---:|---:|---|
| Neural | 128 | 11 | 6, 8, 9, 10, 16 |
| Analytic | 128 | 10 | 6, 8, 10, 15 |

The longer lists were selected after inspecting the pooled constraints. They give no guarantee on another phase. No common pair succeeded across all phases. Even with separate selection per phase, no two readings sufficed on neural phases 106 and 112. Every inter-site conflict was separable using all 17 levels in this sweep. At a known site, eight-bit roughness distinguished every level under ±1 code error throughout.

## An ambiguous transcript

At neural phase 128, site 29 with unknown level 7 produced codes (47, 92, 57) for the two calibration readings followed by the target. Site 41 with level 6 gave (49, 93, 55). Both permit (48, 92, 56). At analytic phase 128 the corresponding first example is site 6 at level 16 or site 18 at level 15, both permitting (49, 96, 113).

We reconstructed the neural and analytic roughness independently. Raw readings agreed to 1e−12 and rounded codes agreed exactly. A second search reconstructed the conflicts from reachable readings, kept only inclusion-minimal constraints and checked the smallest pooled lists in lexicographic order. See the [plan](AnchorPhasePlan.md), [sweep](anchor_phase.py), [independent test](test_anchor_phase.py) and [all phases](anchor-phase.txt). These deterministic model instances test sensitivity, without a population estimate or physical calibration.

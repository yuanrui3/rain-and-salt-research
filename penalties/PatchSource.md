# Which storms produced the roughness ties?

The 164 pairs come from the **training partition**. The [storm plan](PatchStormPlan.md) and [collision plan](PatchCollisionPlan.md) called them “development pairs”. They were used during model development. That wording could suggest the separate 128-pair development partition. The archived plans remain unchanged. The [generator](../transition/rollout.py) and [selection code](study.py) identify the sample unambiguously.

The [audit](patch_source_audit.py) intercepted the original source call and allowed only `train`. It checked that each pair reversed the wet and dry blocks while sharing its initial state and other forcing. Filtering the 512 training pairs by a common block of at least 24 and under 60 minutes gave the following counts.

| Common minutes | 24 | 32 | 40 | 48 | 56 |
|---|---:|---:|---:|---:|---:|
| Pairs | 38 | 33 | 43 | 25 | 25 |

Replaying all four blocks before filtering gave exactly the same ordered states as filtering first. Reconstructed gates and frost codes also matched. Of 98 different-code pairs, 16 matched on the current roughness byte at all sites. The three-probe test retained the same 13 pairs for both materials. Only three had maximum unrounded gaps below 1e-10 byte. Replacing both gates with one eliminated all three-probe ties among different codes.

For those 13 pairs the ten-second control reproduced the archived return counts and peak gaps. At minute samples over 184 minutes, all 13 separated under the constructed cold forcing and none separated during thaw. At the largest cold gap of 30 levels, choosing a single integer for both branches forces an error of at least 15 levels on one branch. This bound applies to a predictor given the tied observations and common future forcing alone. It says nothing about a predictor retaining earlier history or the visibility of the error in an image.

The [audit plan](PatchSourcePlan.md) was written after reading the published results. The [replay](patch-source-audit.txt) shares the evolution law and material evaluators. It checks sample provenance and arithmetic. These selected training examples supply no estimate of frequency on unseen storms.

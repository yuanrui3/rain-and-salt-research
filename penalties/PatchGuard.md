# Protecting the patch between visits at the same label width

A three-micrometre displacement limit fixed both [missed roughness cases](PatchBetween.md) while retaining exact frozen status at the original minute marks. It increased the number of representatives from 2,464 to 2,556. Both fit in 12 bits. This limit protects the two shading inputs at every instant under the specified forcings. A [timing uncertainty study](PatchJitter.md) varies the window for the flag check. It leaves open the possibility of a different ice flag between minutes.

| Required flag agreement | Representatives | Label bits | First uniform bits | Decode-only bytes | Both tables |
|---|---:|---:|---:|---:|---:|
| None | 1,574 | 11 | 11 | 91,494 | 92,872 |
| Minute marks | 2,556 | 12 | 14 | 99,686 | 101,064 |
| Integer seconds | 9,645 | 14 | 14 | 116,070 | 117,448 |

Byte totals use 65,536 labels with the [bitmap layout](PatchCodec.md). Direct depths cost 114,692 bytes and are smaller than either lookup format when exact flags are required every second.

Exact flag boundaries partition the ordered grid into intervals. A representative within an interval can cover at most seven consecutive grid points under the displacement limit. Grouping up to seven at a time and choosing a middle point attains that bound. Summing the rounded-up counts over intervals gives the minimum under this rule. A rendering-only criterion may permit fewer representatives.

At the original minute spacing 1,663 depths changed decoded value. Each bitmap changed at 384 positions. Depth index 10,671 now maps to 10,672 instead of 10,716. At seconds 11,036 and 11,039 the decoded frost byte fell from 35 to 34 against a reference of 33. The maximum roughness gap fell from two to one on each material.

[Plan](PatchGuardPlan.md) · [Calculation](patch_guard.py) · [Independent check](test_patch_guard.py) · [Results](patch-guard.txt)

Witness rows give time, mapping, decoded index, reference and decoded inputs, then peak roughness and component differences for neural and analytic shading.

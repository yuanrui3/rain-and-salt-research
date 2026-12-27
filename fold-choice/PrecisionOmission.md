# An influential storm depends on the fitted model

Out of 73 storm pairs that could reverse a shading ranking somewhere in the [omission study](FeatureOmit.md), **37** could do so at both precisions. But if we require the same feature draw and training partition, only **12 of 303** influential deletions reversed a ranking at both precisions. In five of those twelve, even the affected channel differed.

A reversal means the two fitted models exchanged places on roughness drift or normal drift after one pair was left out of scoring. Each comparison starts from the complete score at its own precision. The continuous and eight-bit calculations use identical predictions before the material input is rounded. A tie counts as no strict reversal in that channel.

| What must match? | Neither | Eight-bit only | Continuous only | Both | Both among affected |
|---|---:|---:|---:|---:|---:|
| Draw and partition, allowing any omitted pair | 26 | 9 | 18 | 11 | 11/38 |
| Draw, partition and omitted pair | 10,193 | 156 | 135 | 12 | 12/303 |
| Omitted pair, allowing any draw and partition | 91 | 30 | 6 | 37 | 37/73 |

The last row lets a storm matter for one fit with continuous frost and another fit with eight-bit frost. The middle row requires the two effects to coincide. Seven of those twelve shared events reversed at least one common channel.

These are paired counts from the same synthetic histories. They do not identify defective storms or estimate how often new storms will be influential. The [secondary plan](PrecisionOmissionPlan.md) followed inspection of the original omission table. Run `python -B precision_omission.py` and compare with the [recorded table](precision-omission.txt). The script checks explicit sets against a second calculation over all 10,496 deletions.

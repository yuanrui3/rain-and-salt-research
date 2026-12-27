# A roughness error four seconds before the last minute mark

On the [minute dictionary](PatchCodec.md), no flag disagreement exposed a shading difference at the same instant. Other observation times did. At second 11,036, the two paths had full coverage but frost bytes 33 and 35. The largest roughness difference reached two levels on both registered materials. The next scheduled minute check at 11,040 passed.

| Solver | Initial rime | Depths over one input level | Depth/event pairs over one input level | Pairs over one shading level per material |
|---|---:|---:|---:|---:|
| Continuous | 0 | 158 | 342 | 2 |
| Continuous | 0.5 | 155 | 336 | 2 |
| Continuous | 1 | 154 | 334 | 0 |
| Ten-second | 0 | 104 | 230 | 0 |
| Ten-second | 0.5 | 104 | 230 | 0 |
| Ten-second | 1 | 104 | 230 | 0 |

We counted each of the 11,017 possible depths and 26 thaw rows at most once per comparison. In each of the first two rows the shading failures affected only depth index 10,671, or 12.271 mm. The first event index was 18 for both, at second 11,036 with clean ice and 11,039 with half rime. No normal component exceeded one byte level. The cold control and all original minute checks passed.

## Checking the intervals between observations

We tested integer seconds and held each stepped value until its next completion. The maximum slope of saturated smoothstep is 1.5. Before the shallower column melts, equal forcing gives equal rime and a fixed depth difference. Thereafter its frozen inputs vanish and the deeper column can have at most that difference left. A displacement of at most 3 µm therefore gives raw coverage and frost gaps bounded by 255 × 1.5 × 3/1,250 and 216.75 × 1.5 × 3/1,600. Both are below one.

For larger displacements, we enumerated times when at least one column still had ice and at least one was below saturation. The [joint input check](PatchJoint.md) covers all admissible adjacent bytes. We evaluated each remaining input pair at four phases and 16 sites on both materials. A second calculation reproduced the violating records with scalar paths and wave tables and tested first witnesses with the transition solver. No subsecond bound is claimed. A [different dictionary](PatchGuard.md) enforces a sufficient displacement bound at the same label width.

[Plan](PatchBetweenPlan.md) · [Calculation](patch_between.py) · [Independent check](test_patch_between.py) · [Results](patch-between.txt)

Rows list weather, step, rime, output, counts of depths and pairs, then maximum gaps floored at one (coverage and frost, or roughness and normal component). The remaining fields give first second, depth and event indices, and the input pairs. Missing witnesses use −1.

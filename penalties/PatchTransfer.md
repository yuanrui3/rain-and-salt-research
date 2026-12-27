# Two-centre calibration failed on both other phases

The [shared-bias study](PatchBias.md) found five two-centre choices that identified all 218 frost codes on phase zero. **Every one failed** on each of the four combinations of a new phase and known material, even with the correct target lookup table. All 16 centres together retained exact identification. We transferred the coordinates only.

| Roughness readings with three alternatives | Phase-zero optima | Successful on 142 | Successful on 251 | Successful on both |
|---|---:|---:|---:|---:|
| Clean, one centre | 11 | 6 | 9 | 5 |
| Patch-wide bias, two centres | 5 | 0 | 0 | 0 |
| Per-centre bias, four centres | 6 | 0 | 0 | 0 |

Success in a phase requires exact identification for both the neural and analytic table. With patch-wide bias, centres 2 and 14 left 102 and 101 ambiguous pairs on phase 142 and 104 and 113 on phase 251. Under the per-centre bias assumption, each of the six four-centre optima also failed in all four combinations. These comparisons cannot establish how many sites a new design would need. Both target phases have appeared in prior development work. A [storm endpoint comparison](PatchStorm.md) also varies coverage.

[Independent scalar replay](test_patch_transfer.py) confirmed every roughness byte and verified that the ±1 offset never clipped. Under this condition, two codes can match exactly when their byte difference is constant across readings and at most two in magnitude, independently per centre or jointly over the patch according to the calibration assumption.

[Plan](PatchTransferPlan.md) · [Computation](patch_transfer.py) · [Results](patch-transfer.txt)

Material rows give counts and largest gaps for the full patch, first frozen design and separate maxima across designs. The next row gives success counts by phase and jointly. Each design row gives centre indices, successful phase and material combinations out of four and worst gap.

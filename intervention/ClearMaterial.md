# A clear thickness reading can hide a material error

The [heater check](README.md) asks whether a candidate predicts ice after the reference is clear. A thickness reading cannot establish that the material returned to its reference appearance. We held every reported thickness and light reading correct and changed only normals or roughness at clear endpoints. The original thickness and joint scores stayed perfect in all six examples. That is consistent with their definitions. The joint score requires film on both branches.

## Where did the error go?

We used the same [invented heater pair](test_pair.py). Two anchors supply three observable clear endpoints. One anchor is clear with the heater off and on. The other becomes clear only when the heater turns on. The [supplementary check](clear_material.py) compares each endpoint to its own clear reference, before and after applying the authoritative coverage mask. Both buffers contain complete material values in the same surface frame.

Each entry below counts endpoints above a fixture tolerance. All columns have denominator three.

| Injected difference | Normal before | Normal after | Roughness before | Roughness after |
|---|---:|---:|---:|---:|
| None | 0 | 0 | 0 | 0 |
| Same roughness error on both clear branches | 0 | 0 | 2 | 2 |
| Normal error removed at washout | 1 | 0 | 0 | 0 |
| Normal error introduced at washout | 0 | 1 | 0 | 0 |
| Normal error persists at washout | 1 | 1 | 0 | 0 |
| Normal error moves to the other anchor | 1 | 1 | 0 | 0 |

The last two rows have identical counts. In the last row, the error disappeared from the newly cleared anchor and appeared at the always-clear anchor on the heater-on branch. A total alone would miss both events. In the second row, replacing roughness 0.09 with 0.5 on both branches changed neither the reported thickness nor the roughness difference between branches.

The [control design](ClearPlan.md) uses the synthetic calibration bounds of 0.015625 degrees and 0.000244140625 roughness units. Equality passes. A missing or malformed row blocks the aggregate. If no clear endpoint is observable, the result is unavailable. Reference identities and endpoint selection are fixed before reading predictions. The light and thickness values in this example are independent test inputs. We did not render the altered materials or establish that a real shader could produce those combinations.

Run `python -B intervention/test_clear_material.py` from the repository root. The [test](test_clear_material.py) changes the delivered material in the original scorer as well as the two buffers in the supplementary check. It also checks a changed mask with fresh metadata, swapped bindings and an empty control set. These are software examples. No engine, visibility or prevalence claim follows.

## What the record checks can catch

The first draft checked each row’s identity only once. In an additional fault injection, moving the raw washout buffer into a different anchor’s delivered slot changed the reported site and stage without raising an error. The draft also returned an empty selection for a missing depth or position calibration. That made an instrument failure look like a valid scene with no clear controls.

The revised interface rejects failed depth, position, normal or roughness calibration before selection. It associates both reference branches, the action slot, declared surface frame, shader, setting and four tolerances with one comparison. Each buffer carries a tag for its comparison, site, branch and stage. All 15 swaps of two intact buffers fail, even when their numerical values coincide. The fixture keeps the same six intended cases and scoring thresholds.

Tags check consistency when they travel with the measurements. Copying values into a correctly tagged buffer or labelling a sample incorrectly at capture can still evade this check. A live study needs independent capture provenance and verification of the actual surface frame.

A [separate precision check](NormalPrecision.md) examines the angle decision close to its threshold and reports failures with reduced-precision normals. The [roughness census](Roughness.md) shows which errors a decoder can avoid when it knows the source grid.

# A save can preserve the wrong state perfectly

**At 12 seconds the contact record was absent in both early-eviction runs. One retained the stamp at 56 locations. The other lost it everywhere.** Both survived a save and reload without further change.

[Design and future contact requirements](Plan.md) · [Simulator and restart checks](check.py) · [Independent scalar audit](audit.py) · [Full report](results.txt)

## What the checkpoint tests

We used the [same prescribed deposit](../contact/README.md) on a fixed plane with 221 locations. The ordinary run clears the remaining film at 14 s and evicts the record at 16 s. We moved eviction to 10 s, first leaving the film intact and then deliberately rebuilding it as if the stamp never happened. The latter fault affects the simulation whether or not anyone saves. Each comparison has a matched no-stamp control.

We serialized the ordered film values and clock to JSON along with a surface identifier, branch, policy and record flag. Restarts at or before each observation produced exactly the same film as uninterrupted execution under that policy. The 624 checks include zero-length continuations and four subdivisions per restart. They are repetitions of one example. Six malformed or incompatible checkpoints were rejected. These checks assume a fixed forcing schedule and a trusted array order.

## What the checkpoint misses

We computed the stamped minus unstamped response at every location. The table compares each response with the ordinary uninterrupted response at 12 s. The material is the same frozen network on each branch. Errors are mean absolute discrepancies for thickness and roughness and mean vector distance for the normal response.

| Eviction policy | Stamped record present | Sites with a thickness effect | Thickness error (mm) | Roughness error | Normal error |
|---|---|---:|---:|---:|---:|
| Ordinary | Yes | 56 | 0 | 0 | 0 |
| Remove record early | No | 56 | 0 | 0 | 0 |
| Remove record and reconstruct without stamp | No | 0 | 0.071267 | 0.029496 | 0.004114 |

On the 56 sites with film in only one reference branch, the reconstruction fault cost 0.281250 mm, 0.116402 in roughness and 0.016235 in normal response. Restricting this comparison to sites wet in both branches leaves no observations. By 14 s every policy had zero discrepancy, even though the ordinary record persisted. Testing only at that later endpoint would miss the premature loss.

The independent check uses integer film arithmetic and a separate scalar evaluation of the trained weights. It checks the reported response errors against the same synthetic material. It cannot establish material accuracy, real contact, visual quality or storage behavior in any game. The early removal time and reconstruction fault were chosen by design. The [future test](Plan.md#prospective-contact-test) requires separate evidence of contact, retained physical state and storage pressure.

In a [fixed-site comparison](FixedRestart.md), all 54 originally eligible sites improved in thickness, roughness and normal distance. All three means rose when eligibility was recomputed at 12 seconds. Eleven of the 19 entrants had larger normal errors.

## Reproduction

From the repository root run `python -B restart/check.py` and `python -B restart/audit.py` with NumPy and assertions enabled. The first prints the report, the second checks the archived numbers. The full reproduction also compares the live and archived reports.

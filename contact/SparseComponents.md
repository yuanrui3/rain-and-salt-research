# Ten readings at eight sites

Only one eight-site design succeeded with two extra normal components. Read roughness at sites **0, 1, 2, 3, 4, 5, 13 and 15**, the x component of the normal at site 0 and the y component at site 4. This design identifies both the shift and the surface, even if the lost site changes at each visit. One extra normal component never sufficed.

This saves four readings over [two whole normal triples](SparseNormals.md). With one more location, [roughness alone](HiddenPhase.md) still needs just nine readings. These are counts of signed differences before a loss. A lost location erases every reading there.

## Search

The [plan](SparseComponentsPlan.md) keeps the four synthetic phases, 33 shifts, known motion and exact eight-bit codes. The shift task hides the phase. The joint task requires both labels. Every site must supply roughness. The optional readings are individual tangent-space normal components fixed before the walk.

| Task | Extras | Designs | Distinct panels |
|---|---:|---:|---:|
| shift | 0 | 0 | 0 |
| shift | 1 | 0 | 0 |
| shift | 2 | 1 | 1 |
| joint | 0 | 0 | 0 |
| joint | 1 | 0 | 0 |
| joint | 2 | 1 | 1 |

The 144 panels that can recover the shift with every channel available exhaust all possible winners. We tested 301 designs on each, comprising the base design, 24 individual extras and all 276 pairs. This includes pairs at one location. Both tasks therefore considered 43,344 designs.

## Removing the first extra reading

Remove x at site 0. Compare shifts −15 and +15 on surface 102. At offsets 0, −1 and −2 erase sites 15, 0 and 4 respectively. Every retained reading then matches. Restoring x at site 0 makes the first visit decisive because x differs there and roughness differs at site 15. No single site loss can hide both distinctions.

Run `python -B contact/test_sparse_components.py`. The [search](sparse_components.py) checks extra channels on pairs still ambiguous under roughness alone. The [second enumeration](test_sparse_components.py) reconstructs the material, evaluates all design choices by set operations and checks the witness by projecting readings. Both also recover the earlier counts of three successful two-triple designs for shift recovery and two for joint recovery.

Uniqueness refers to this restricted design space. The experiment does not determine what happens if a site can omit roughness, if the measurements have noise or if the decoder sees a new phase. A [follow-up](FreeComponents.md) addressed the first question and found that making roughness optional still required ten readings.

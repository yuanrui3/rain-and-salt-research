# Ten readings remain necessary when roughness is optional

At eight sites, dropping the requirement to measure roughness everywhere did not improve the minimum. **Ten signed scalar readings per visit** are necessary and sufficient for shift recovery with phase hidden, and for recovering both phase and shift. Nine sites measuring roughness alone still need just nine readings. These two designs give the [complete trade-off](PanelFrontier.md) for both tasks.

Each of eight locations supplies a nonempty subset of the three normal components and roughness. A lost location removes every selected component there. We retain the [earlier example](SparseComponents.md) with four synthetic surfaces, 33 shifts and known motion. The design is fixed before the walk.

## How many designs were ruled out?

Only 144 eight-site panels can recover the shift when all components are available. We can exclude every other panel at once, because discarding components cannot distinguish an already ambiguous pair. We include all 144 in both searches even though just 139 can identify both labels.

| Task | Readings | Designs covered | Successful designs | Successful panels |
|---|---:|---:|---:|---:|
| shift | 8 | 9437184 | 0 | 0 |
| shift | 9 | 113246208 | 0 | 0 |
| joint | 8 | 9437184 | 0 | 0 |
| joint | 9 | 113246208 | 0 | 0 |

At cost eight there are four choices per site. At cost nine choose one of eight sites for a pair, one of six pairs there and one of four components at each other site. The table counts the designs covered by the proof, including blocks excluded together.

At cost ten, read roughness at sites 0, 1, 2, 3, 4, 5, 13 and 15, x at 0 and y at 4. We rechecked this design directly. The [plan](FreeComponentsPlan.md) stops there. It does not determine whether other ten-reading solutions exist with roughness optional.

## How the exclusion works

Assign channels to sites in increasing index order. At each intermediate step, temporarily grant every remaining site all four components, even if that exceeds the budget. If two candidates can still be confused on an allowed walk, every completion of those choices fails. A witness gives the pair and a walk on which they differ at no more than one site per visit. That site can disappear.

Run `python -B contact/test_free_components.py`. The [search](free_components.py) passes every rejected prefix and a witness to the [independent verifier](test_free_components.py). The verifier reconstructs the field, checks the site differences on actual walks, rules out overlaps between rejected prefixes and counts completions by a separate recurrence over all 15 nonempty masks. This proves exclusion within the stated finite design space. The readings are exact differences of rounded outputs. They do not represent compressed bytes or observations from a physical camera.

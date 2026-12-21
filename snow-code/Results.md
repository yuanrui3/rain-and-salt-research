# One curve fits all nine red snow sweeps at 2% but fails at 1%

At 1%, the three specimens each admit their own curve across three viewing zeniths. No single curve fits all three specimens, even before rounding. With separate curves the chosen half-precision encoding also missed 1% for S3. Another encoding could still succeed.

Each row contains seven azimuths from one specimen and one viewing zenith. The nine rows contain 63 measured reflectances at 700 nm. A shared decoder assigns a baseline and a gain to each row and uses five interior curve values across all nine. Its endpoints are fixed. A separate decoder per specimen instead shares each curve across three zeniths. The [protocol](Plan.md) fixes the comparison. We had already studied these same readings under other models.

## Can the curve fit every sampled direction?

A yes requires one joint solution within the stated relative error at **every** entry of that group. S1, S2 and S3 have separate curves in the first three columns. The next column requires one common curve. The two control counts use the earlier [constant and monotone bounds](../snow-angle/Results.md). Direct refers to storing each original reading separately in binary16.

| Tolerance | S1 | S2 | S3 | Shared across all | Constant rows | Independent monotone rows | Direct |
|---|---|---|---|---|---:|---:|---|
| 1% | yes | yes | yes | no | 0/9 | 9/9 | pass |
| 2% | yes | yes | yes | yes | 0/9 | 9/9 | pass |
| 5% | yes | yes | yes | yes | 3/9 | 9/9 | pass |

## What survives rounding?

For each feasible group we tried a tighter tolerance first, then used the original if needed. Each error is the largest absolute deviation divided by the corresponding original reading, expressed as a percentage. Decisions use exact values before display rounding. A failed rounded trial rejects only that particular encoding. The target is a solver constraint, so a smaller actual error than the target is possible. Direct uses the same bytes at all three thresholds.

| Tolerance | Group | Solver target | Bytes | Largest relative error | After rounding |
|---|---|---|---:|---:|---|
| 1% | S1 | 0.900000% | 22 | 0.920522% | pass |
| 1% | S2 | 0.900000% | 22 | 0.919743% | pass |
| 1% | S3 | 1.000000% | 22 | 1.021229% | fail |
| 1% | direct | — | 126 | 0.029850% | pass |
| 2% | S1 | 1.800000% | 22 | 1.824546% | pass |
| 2% | S2 | 1.800000% | 22 | 1.816065% | pass |
| 2% | S3 | 1.800000% | 22 | 1.826594% | pass |
| 2% | pool | 1.800000% | 46 | 1.824956% | pass |
| 2% | direct | — | 126 | 0.029850% | pass |
| 5% | S1 | 4.500000% | 22 | 4.519816% | pass |
| 5% | S2 | 4.500000% | 22 | 4.526049% | pass |
| 5% | S3 | 4.500000% | 22 | 4.522626% | pass |
| 5% | pool | 4.500000% | 46 | 4.524238% | pass |
| 5% | direct | — | 126 | 0.029850% | pass |

At 2%, the shared curve and nine pairs of coefficients occupy 46 bytes compared with 126 for the direct table, a reduction of 63.5%. The direct table is more accurate. The 5% trial uses the same byte count and permits larger errors because the solver seeks feasibility at each tolerance independently.

The payload excludes grid coordinates, headers, decoding code and alignment. Arithmetic on decoded numbers is exact in this test. No runtime shader, perceptual threshold or packaged asset saving was measured. These scans sample reflected light from separate laboratory specimens under fixed illumination. The test gives no prediction for unsampled directions, RGB appearance or weather changes. Three incomplete sweeps at 30° viewing zenith remain excluded.

## Reproduction

The [archive](scores.txt) records exact errors and feasibility flags. The first line gives the direct byte count and maximum relative error. Each block gives the tolerance in percent, group, decision and, when available, solver target, bytes, maximum relative error and rounded verdict. Its final line gives the constant and monotone row counts and direct verdict. The [table checker](table.py) uses the archived bounds independently. The [synthetic checks](Checks.md) include a second mathematical test for two rows.

To replay from the three original files, set SOURCE to their directory and run from the repository root. The second command checks the original decimal selection, two-row implications of successful group fits, control counts, integer decoding of the half floats and reconstruction errors. Both use the same joint solver. The default offline reproduction checks the derived tables and synthetic examples without downloading the measurements.

```sh
python -B snow-code/study.py --source "$SOURCE" | cmp - snow-code/scores.txt
python -B snow-code/validate_source.py --source "$SOURCE" | cmp - snow-code/scores.txt
```

Derived from Marie Dumont, Frederic Flin, Aleksey Malinka, Olivier Brissaud, Pascal Hagenmuller, Philippe Lapalus, Neige Calonne, Anne Dufour, Edward Ando and Sabine Rolland du Roscoat (2021), *Experimental and model-based investigation of the links between snow bidirectional reflectance and snow microstructure* [dataset], [PANGAEA](https://doi.org/10.1594/PANGAEA.935028), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected the nine complete red sweeps described above and report derived representation tests and errors. See the [scan selection](../snow-angle/Plan.md) for file names and geometry.

# Changing the stored baseline let the third snow specimen meet 1%

Keeping the three original rounded baselines for specimen S3 made the 1% target impossible, even with free choice of all its half-precision gains and curve values. Both searches found a feasible solution on the fifteenth baseline tuple. The maximum error for the returned S3 table was 0.999806%, down from 1.021229% at exactly the same storage cost.

We used the [same nine complete 700 nm sweeps](Results.md), with **one curve per specimen** and separate gains and baselines for each viewing zenith. That gives 22 bytes per specimen and 66 bytes overall, compared with 126 bytes for the direct binary16 table. The earlier 46-byte scheme shares one curve across all specimens. Its impossibility at 1% follows already in real arithmetic and is unchanged here.

## What was searched?

The [protocol](LatticePlan.md) keeps the original failure as the control. We reran that control and verified the earlier archive. The fixed column permits changes to gains and curve values while holding the three rounded baselines fixed. Overall permits changing those baselines as well. A tuple is a choice of all three baselines. Each search tries the original tuple first.

| Specimen | Direction | Original error | Fixed | Overall | Tuples | Iterations | Returned error |
|---|---|---:|---|---|---:|---:|---:|
| S1 | up | 0.920522% | yes | yes | 1 | 2 | 0.999817% |
| S1 | down | 0.920522% | yes | yes | 1 | 3 | — |
| S2 | up | 0.919743% | yes | yes | 1 | 2 | 0.999976% |
| S2 | down | 0.919743% | yes | yes | 1 | 3 | — |
| S3 | up | 1.021229% | no | yes | 15 | 45 | 0.999806% |
| S3 | down | 1.021229% | no | yes | 15 | 45 | — |

Each error is the largest absolute change divided by its original reading across 21 measurements. The upward search starts with zero gains and returns the first passing table. The downward search starts from the largest finite binary16 gains and checks feasibility independently. Its table is not used for scoring. The iteration counts measure search work in this implementation. They are neither frame times nor counts of all possible solutions.

Both searches agreed on every decision. For S1 and S2 the original encodings already passed. Their new errors actually increased because the search stops at the first feasible table. This is an existence test. The very small margins below 1% make it particularly important to check actual decoder arithmetic before using the format.

The program serializes each returned table in little-endian binary16, decodes the bits independently, and checks the reconstructed values with rational arithmetic. This tests the format at measured angles. It does not establish fidelity after finite-precision shader operations, between directions or on new material samples. The question was selected after seeing the original rounding miss. A [separate bound](Decode.md) covers one specified single-precision decoder.

## Reproduction

The [archive](lattice.txt) records maximum errors as fractions, both decisions and search effort. The default offline tests check the table, tiny grids, constructed boundaries and the integer decoder. To regenerate the archive from the three original scans, set SOURCE to their directory and run from the repository root.

```sh
python -B snow-code/lattice_study.py --source "$SOURCE" | cmp - snow-code/lattice.txt
```

Derived from Marie Dumont, Frederic Flin, Aleksey Malinka, Olivier Brissaud, Pascal Hagenmuller, Philippe Lapalus, Neige Calonne, Anne Dufour, Edward Ando and Sabine Rolland du Roscoat (2021), *Experimental and model-based investigation of the links between snow bidirectional reflectance and snow microstructure* [dataset], [PANGAEA](https://doi.org/10.1594/PANGAEA.935028), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We selected the nine complete red sweeps described above and report derived representation tests and errors. See the [scan selection](../snow-angle/Plan.md) for file names and geometry.

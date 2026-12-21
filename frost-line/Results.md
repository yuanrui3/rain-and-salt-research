# When does a single frost blend fit three reflectances?

**All six full records rejected a straight blend. All six passed at one reported standard deviation when we restricted the test to visits with positive spreads in all three bands.** The change matters because each record ends with several reported zeros. Treating those zeros as exact measurements imposes a much stronger condition than allowing realistic instrument error.

## What a single blend predicts

Suppose a material under fixed observation conditions interpolates linearly between two spectra A and B. Each visit gets its own unrestricted blend fraction in [0,1]. The three reflectances at that visit must be compatible with one point on the segment joining A and B. Neither endpoint need be observed. Even an average over different fractions stays on that line if all runs share the same two endpoints and all bands share a fraction per run.

We used [Spadaccia et al.'s laboratory archive](https://doi.org/10.5281/zenodo.7681502). The [associated paper](https://doi.org/10.1016/j.icarus.2023.115503) studies frost on regolith analogues. Its measurements include reflected light at phase angles of 50° and 61°. File suffixes 5 and 16 refer to the polarimetric geometry. We used reflectance at 450, 550 and 750 nm, with each file evaluated separately. These bands do not represent an ordinary RGB image.

## An unexpected limitation of the full records

For every mean we allowed an interval extending k times its reported standard deviation on either side. We asked if a single line intersects all the resulting boxes. Under the [original plan](Plan.md) none of the 96 tests passed. These comprise six files, four allowances and four measurements per allowance, namely three band pairs and the full spectrum sampled at three bands.

Our [follow-up](Spread.md) found that the first three visits in each zero-spread suffix were noncollinear in **all 18 two-band projections**. Their boxes are points at every finite k. This alone rules out a common line even at arbitrarily large multipliers. The file headers give no per-visit replicate counts. A reported zero does not certify a noiseless measurement.

| Source file | Positive spreads | Zero spreads | Fits at k = 0 | k = ½ | k = 1 | k = 2 |
|---|---:|---:|---|---|---|---|
| CR_16 | 41 | 11 | No | No | Yes | Yes |
| CR_5 | 41 | 11 | No | No | Yes | Yes |
| mars_cold_16 | 51 | 12 | No | Yes | Yes | Yes |
| mars_cold_5 | 51 | 12 | No | Yes | Yes | Yes |
| mars_hot_16 | 51 | 7 | No | Yes | Yes | Yes |
| mars_hot_5 | 51 | 7 | No | Yes | Yes | Yes |

The four decisions per row here apply only to the **positive-spread subset** and require one blend across the three bands. It retains 286 of 346 reported time records. At half a standard deviation the 450 and 750 nm pair already ruled out the blend in both CR files. The other two band pairs passed in those files. All four MGS-1 files passed jointly at that allowance.

This is a change of both measurement support and tolerance. The restricted test omits the end of the trajectory. A successful fit there cannot establish whether the final visits follow the same law. The six files can share physical runs. A reported spread sets the scale of a deterministic challenge. It is neither a simultaneous confidence interval nor a lower bound on instrument noise.

## Verification

This is an application of classical line transversal geometry. [Goodman, Holmsen, Pollack, Ranestad and Sottile, equations (1.1)–(1.2) and the proof of Theorem 2′](https://arxiv.org/pdf/math/0409219#page=3) express intersection with an axis-aligned box in Cremona coordinates. After orienting the axes our w is their reciprocal direction and our b is the negative of their scaled position. We apply those inequalities to reported reflectance intervals. We claim no new convexity theorem.

A band whose intervals all overlap can stay constant. For each remaining band we try both orientations up to global reversal. A positive inverse slope w and offset b map a reflectance interval [l,h] to possible blend coordinates [wl + b, wh + b]. At each visit these intervals need a common point. For every ordered band pair i,j this requires

    bⱼ − bᵢ ≤ wᵢ hᵢ − wⱼ lⱼ.

Keep the tightest bound across visits for each ordered pair. Summing around any cycle cancels the offsets. A negative sum proves impossibility at those slopes. When no cycle is negative, shortest paths from a shared zero-cost source give compatible offsets. Normalize the inverse slopes to sum to one. Each failed cycle removes part of the simplex by a linear inequality. There are finitely many cycles and choices of contributing visits, and each new cut excludes the candidate that produced it. The [solver](geometry.py) uses rational arithmetic throughout. A feasible set yields common blend coordinates that can be rescaled to [0,1].

A [second calculation](check.py) verifies each positive result by interpolation between actual witness endpoints. For every rejected orientation it reconstructs cycle inequalities from the input boxes and proves infeasibility by Fourier–Motzkin elimination. On the restricted data a third calculation checks the allowable slopes directly for all 72 two-band problems. Reversing record order preserved all restricted results. In a separate [four-box example](test_geometry.py), each two-band projection admits a line while the full problem does not. This failure of pairwise sufficiency occurred in the constructed example only.

This test permits a new blend fraction at every visit, so it cannot test whether that fraction is predictable from temperature, frost thickness or weather history. The archive alone also leaves timing between bands and registration of individual surface points unresolved. It supplies no direct target for a shading normal or a microfacet roughness value on a temperate pond.

## Reproduction

The public CPU suite runs `python -B frost-line/test_geometry.py` and `python -B frost-line/test_report.py`. It verifies the geometry on invented examples and reconciles the [full](results.txt) and [restricted](spread.txt) classifications with this report. To reproduce the measured comparisons, place the six original version 1 text files together, unchanged. From the repository root run the following, replacing SOURCE with their directory.

```sh
python -B frost-line/measure.py SOURCE
python -B frost-line/spread.py SOURCE
```

Both readers verify the [original file hashes](inputs.txt). No raw laboratory readings are included. Classifications and counts are derived from S. Spadaccia, L. Patty, N. Thomas and A. Pommerol, [Zenodo 7681502, version 1](https://doi.org/10.5281/zenodo.7681502), 2023, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

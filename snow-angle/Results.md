# The red snow measurements allow a rising response, but rule out a constant at 1%

Across the nine complete 700 nm sweeps, the largest adjustment needed to make reflectance nondecreasing with azimuth was **0.359% or less** of each reading. A constant response needed more than **3%** in every complete sweep. The comparison matters for a small shader. Angular variation was substantial even though the ordering alone gave no reason to discard the conventional specular model at the chosen tolerances.

[Design fixed before optical access](Plan.md) · [Every bound and witness](bounds.txt) · [Counts by sample](counts.txt) · [Measurement checks](README.md)

## Which sweeps contradict a nondecreasing response?

At each wavelength, within each sample and viewing zenith, we require all seven azimuths. Three out of twelve red sweeps were incomplete. No values were imputed. A sweep counts against the model at a stated tolerance only if its minimum adjustment strictly exceeds it.

| Wavelength | Complete | Missing a direction | Above 1% | Above 2% | Above 5% |
|---|---:|---:|---:|---:|---:|
| 700 nm, red | 9 | 3 | 0 | 0 | 0 |
| 900 nm, infrared | 9 | 3 | 0 | 0 | 0 |
| 1300 nm, infrared | 6 | 6 | 0 | 0 | 0 |
| 1500 nm, infrared | 6 | 6 | 4 | 4 | 1 |

Seven of the nine complete red sweeps had some decrease at printed precision. None required even 1% flexibility to restore the ordering. Requiring a constant or a nonincreasing response instead yielded the same minimum adjustment for each complete red sweep. For six of the nine that adjustment exceeded 5%.

The one 5% violation occurred in infrared. At 1500 nm, sample S2 viewed at 60° required about 7.09% flexibility because the reading fell from 120° to 150° azimuth. The authors discuss weak reflectance and measurement uncertainty at this wavelength in [§3.3](https://tc.copernicus.org/articles/15/3921/2021/). It is inappropriate to infer a visible rendering defect from that result.

The test asks whether **any nondecreasing sequence** could fit. A single GGX shader with fixed parameters across views has further constraints. We did not fit one or demonstrate that one suffices. The thresholds are sensitivity checks on reported values. Unknown errors in calibration, the finite field of view and changes over the hours of acquisition limit physical interpretation. Paired angles and bands are not independent trials.

## Measurement conventions and controls

The [dataset record](https://doi.pangaea.de/10.1594/PANGAEA.935028) identifies the selected directory as measured bidirectional reflectance factors. [Dumont et al., §§2.3 and 3.2, Appendix A](https://tc.copernicus.org/articles/15/3921/2021/) describe the Spectralon reference for these wavelengths and the limitations at high incidence. We used the reported dimensionless factors directly, at 30° incidence. We did not recalibrate the instrument. Values above one were permitted. No selected finite entry was nonpositive.

Two parsers agreed exactly on coordinates and printed values. The first coordinate is in micrometres. All three spectra have 1030, 1050, 1070 and 1090 nm in place of nominal 1040, 1060 and 1080 nm. Both 10 nm steps lie outside the four tested bands. Each requested wavelength occurred exactly. No geometry was duplicated at a given wavelength. The 18 omissions were all missing 0° azimuth entries. Their cause is not assumed.

## Verification and provenance

The [scoring program](measure.py) computes exact fractions from decimal entries. For each positive lower bound it checks a feasible sequence at the boundary and every pair attaining the bound. The field replay also checked feasibility from the opposite interval endpoints. In the [report](bounds.txt), each of the three orders has an absolute bound in BRF units, its maximizing azimuth pairs, a fractional bound and its pairs. Pairs are in degrees, sorted lexicographically. A dash denotes zero discrepancy.

The default reproduction rechecks the archived derived scores, summaries, synthetic cases and corrupted inputs. To independently regenerate the scores, obtain the three optical files named in the [plan](Plan.md) from PANGAEA. From the repository root run the following, setting the directory to the folder containing those files. The program verifies all three digests. No original scans are included.

```sh
python -B snow-angle/measure.py --source "/path/to/optical measurements"
python -B snow-angle/test_report.py
```

Derived from Marie Dumont, Frederic Flin, Aleksey Malinka, Olivier Brissaud, Pascal Hagenmuller, Philippe Lapalus, Neige Calonne, Anne Dufour, Edward Ando and Sabine Rolland du Roscoat (2021), *Experimental and model-based investigation of the links between snow bidirectional reflectance and snow microstructure* [dataset], [PANGAEA](https://doi.org/10.1594/PANGAEA.935028), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include selecting the stated scans, wavelengths and angles, converting wavelength units and reporting derived tolerances and counts.

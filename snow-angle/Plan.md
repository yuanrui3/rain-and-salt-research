# Can an ordinary snow shader match the ordering of measured directions?

## Purpose

Test a necessary condition before fitting a material. For a flat normal, can any nonnegative mixture of conventional isotropic GGX reflection lobes over a constant diffuse term reproduce the changes in measured snow reflectance as the observer moves around the sample? This is a retrospective test of a restricted family. The source paper already describes anisotropy and discusses forward scattering. We have read it and the ZIP directory. We have not used optical response files to choose the test.

## Source and geometry

Marie Dumont, Frederic Flin, Aleksey Malinka, Olivier Brissaud, Pascal Hagenmuller, Philippe Lapalus, Neige Calonne, Anne Dufour, Edward Ando and Sabine Rolland du Roscoat (2021). *Experimental and model-based investigation of the links between snow bidirectional reflectance and snow microstructure* [dataset]. [PANGAEA 935028](https://doi.org/10.1594/PANGAEA.935028), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use only optical measurements. Record every selection and transformation. Do not substitute simulations or use them to infer missing measurements.

Use the authors' [Tables A1–A3](https://tc.copernicus.org/articles/15/3921/2021/tc-15-3921-2021.pdf#page=19). Select the three long scans at 30° incidence, one per sample. Their directory names in order S1, S2, S3 are `2012_run2a`, `2013_run2a`, `2013_run2a_ech2a`. Exclude 60° illumination because of possible holder reflections discussed in [§3.2](https://tc.copernicus.org/articles/15/3921/2021/). All three selected scans include 700 nm at the red end of the visible spectrum. Use this as the primary wavelength. Report 900, 1300 and 1500 nm separately as infrared checks, never as visible colours. Compare common viewing zeniths 30°, 45°, 60° and 70°. Retain the seven nominal relative azimuths 0°, 30°, 60°, 90°, 120°, 150° and 180° in order. The convention measures the angle between projections of the outward source and receiver directions. The authors identify 180° with forward scattering. A zenith view has undefined azimuth and is excluded.

Before scoring verify axis labels, units, run identities, precision, sample mapping, signs, missing flags and row counts independently of the response ordering. Check that the records carry the bidirectional reflectance factor (BRF). Restrict any further access to the three listed files and metadata. Stop on unresolved schema or calibration, conflicting geometry or an unexplained duplicate. Keep values above one. Report missing or invalid cells without interpolation. Do not treat a finite nonpositive entry as a valid reflectance for relative errors. Require all seven distinct directions for the primary comparison, identifying any omissions. Where an explicitly documented obstruction leaves fewer, report the available directions separately as a sensitivity analysis only, with at least four valid directions. No alternate runs or wavelengths.

## Necessary condition

Let l and v be unit directions toward the light and viewer, n the common normal, h the normalized sum of l and v. Let c = l·v. At fixed positive zenith cosines, c decreases as relative azimuth increases from 0° to 180°. Then

    n·h = (n·l + n·v) / sqrt(2 + 2c)
    v·h = sqrt((1+c)/2).

For 0 < α ≤ 1 the [GGX distribution](https://www.graphics.cornell.edu/~bjw/microfacetbsdf.pdf) is proportional to α² / [1 − (1−α²)(n·h)²]². It is nondecreasing along this sweep. With 0 ≤ F₀ ≤ 1, [Schlick's approximation](https://doi.org/10.1111/1467-8659.1330233), F₀ + (1−F₀)(1−v·h)⁵, is also nondecreasing. Separable isotropic Smith masking and the denominator 4(n·l)(n·v) are constant at these zeniths. Therefore the reflected signal is nondecreasing in azimuth for each such lobe. Addition with nonnegative, angle-independent weights, a constant diffuse term, and positive constant scaling preserve this order. The constant-only control and the decreasing-order alternative give comparisons.

This statement concerns a single macroscopic normal with a specified reflection law. It excludes tilted normals, changing shadows, spatial mixing, a direction-dependent diffuse term, volume scattering, general Fresnel laws and other masking models. Finite apertures and drift can matter in a real instrument. It is neither a universal law for snow nor a performance claim about a particular engine.

## Fixed scores and decisions

For each eligible sweep report the smallest uniform absolute tolerance and the smallest uniform fractional tolerance relative to each measurement that admit a nondecreasing response. For every earlier and later pair a,b use the positive parts of (a−b)/2 and (a−b)/(a+b), respectively. Take the maximum over pairs for each score, breaking ties in ascending azimuth order. Verify by constructing a compatible sequence using cumulative maxima of the lower interval endpoints. Check the same scores for reversed order and for a constant by intersecting all intervals. Report full sweep counts, witnesses and ties. Do not tune a shader against these values.

Report whether the nondecreasing family is excluded at 1%, 2% and 5% uniform fractional tolerances, with strict inequality. These are sensitivity levels, not confidence intervals. The main question is whether any complete 700 nm sweep requires more than 5%. Report every sample separately. If no counterexample occurs, distinguish full coverage from missing coverage. A compatible ordering cannot establish that a shader fits. Without independent error bounds a violation can only describe the printed measurements.

## Checks

Use exact arithmetic on decimal entries. Independently verify by interval feasibility, including the exact boundary and all maximizing witnesses. Verify angle conventions using direct vectors and both scalar identities. Test repeated values, constant curves, sign reversal, small positive values, scaling, skipped observations and invalid metadata before scoring. Stop interpretation on discrepancies. With no fitting, held-out generalization is outside scope. Adjacent directions, wavelengths and material samples are not independent trials. This test does not measure registration, time evolution or realism in motion.

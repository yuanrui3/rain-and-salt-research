# Can two views aimed at one spot sample different soil?

**Yes, even when both footprints fit inside the sample.** In an idealized example the probe axis hits the centre of a 10 cm tray in both views. Turning from one side to the other can change a uniformly averaged reading by 33.24% of the signal range with no change in the material. That is a worst case for one assumed geometry and weighting rule. It is not an estimate of error in a field study.

## Why check the footprint?

[Gao et al. (2021), §§2.2 and 3.1](https://www.mdpi.com/2072-4292/13/7/1402) describe directional spectra of tidal-flat soils as moisture changes during drying. Their protocol includes gravimetric water measurements. The reported probe geometry includes a 25° field angle, a height of 10 cm for a vertical reading and a spot about 8.8 cm across. Their data availability statement rules out a public replay. We used the published description only.

The [FieldSpec 4 manual, p. 17](https://fsf.nerc.ac.uk/assets/documents/ASD/FieldSpec4.pdf#page=22) gives a rough diameter of half the working distance for the bare fibre. A point receiver with a full 25° angular opening gives a diameter of 2 × 10 × tan(12.5°) = 4.43 cm. To obtain 8.8 cm in that ideal model requires a 47.50° full opening at 10 cm, or a 19.85 cm distance at 25°. These three nominal specifications therefore cannot identify one footprint under that model. The optical origin, angular response and actual mounting geometry would need independent calibration. We make no claim about the authors’ actual sampled area.

[Mac Arthur, MacLellan and Malthus (2012)](https://doi.org/10.1109/TGRS.2012.2185055) measured directional response in two other field spectroradiometers. A nominal angular extent alone cannot establish equal sensitivity throughout a footprint. We use uniform weights per unit area here to isolate just the geometry.

## Two ways to hold the probe

Assume a flat surface, a circular sample of radius 5 cm, a 12.5° half-angle and a cone whose axis intersects the sample centre. For each tilt compare keeping the distance along the axis at 10 cm with keeping vertical height at 10 cm. We also compare two opposite viewing azimuths at each tilt. This is a sensitivity calculation. It does not assign either mounting rule or a particular azimuth sequence to the study.

| Tilt | Farthest point from centre in cm, fixed distance | Farthest point in cm, fixed height | Opposite-view total variation on the full plane |
|---:|---:|---:|---:|
| 0° | 2.22 | 2.22 | 0.0000 |
| 10° | 2.34 | 2.38 | 0.0498 |
| 20° | 2.57 | 2.73 | 0.1026 |
| 30° | 2.94 | 3.39 | 0.1625 |
| 40° | 3.56 | 4.64 | 0.2355 |
| 50° | 4.69 | 7.29 | 0.3324 |

At 50° the fixed-distance footprint fits. The fixed-height footprint extends beyond the model tray. The last column describes **unclipped** ellipses. It does not characterize a reading after clipping the support to the tray, renormalizing weights or admitting background. Under [uniform sensitivity per solid angle](Angular.md) the same centred edge gives equal readings, even as a different static pattern gives a larger discrepancy.

## Calculation

Let d be the axial distance, θ the tilt from vertical and α the half-angle. For fixed height z use d = z / cos θ. Place the aimed point at the origin and x along the tilt. Within the cone a point satisfies

    x² cos² θ + y² ≤ tan² α (d + x sin θ)².

Assume θ + α < 90°. Put t = tan α and A = cos² θ − t² sin² θ. Completing the square gives an ellipse with centre offset c = d t² sin θ / A, axial semiaxis a = d cos θ t / A and transverse semiaxis b = a √A. Its farthest point lies at c + a because c ≥ 0 and a ≥ b.

The opposite views have centres ±c. Scaling both coordinates by their semiaxes gives unit disks centred at ±k, where k = c/a = tan θ tan α. Under uniform area weights the [total variation](Sampling.md) is the fraction of one disk outside the other. Splitting the overlap at the midline and integrating circular segments gives

    TV = (2/π) [asin(k) + k √(1 − k²)].

For a static, view-independent signal in [0,1], the difference between the two weighted means is at most TV in magnitude. A signal equal to one on the positive x half-plane and zero elsewhere attains the bound. A spatially constant signal gives zero. The example requires neither a specular highlight nor a physical change in water content.

## Implication for registered material comparisons

Before attributing a change to roughness, verify the instrument response over the patch, including wavelength dependence, pose, timing and possible background. Project each candidate surface through those same weights. Keep a reading from the whole sample as one observation. Gravimetric moisture of the tray alone cannot label local surface water or a normal map. A drying sequence alone cannot isolate the effect of reversing two weather events.

Run `python -B observability/cone.py` for [the geometry and checks](cone.py) and compare with [the numeric output](cone.txt). A separate calculation projects 8,192 boundary rays per configuration, checks the ellipse equation and maximum radius, clips opposite polygons at the midline and recovers the half-plane response within 5 × 10⁻⁷ in all twelve configurations. No measurements or images enter the code. Run `python -B observability/test_cone.py` for a [separate table check](test_cone.py) using an extreme ray and numerical integration across the disk.

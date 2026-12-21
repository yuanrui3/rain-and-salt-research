# A wheel track is scanned at a different time from contact

[Takehana, Ares and colleagues (2025), §§2–4](https://doi.org/10.3390/aerospace12010071) drove a model wheel over prepared sand, lifted it clear, returned the cart and scanned on a second forward trip. This isolates the scanner from the vertical motion of the loaded wheel. It also makes the age of the track at measurement depend on both passes.

## Which time does a point represent?

Let x measure distance along a straight track. Suppose the contact reference moves at constant speed v and the scanner at constant speed s. Let d be the time between the two reference crossings at x = 0, including a constant sensor offset. Then

    age(x) = d + x (1/s − 1/v).

Matched speeds give the same age everywhere under these assumptions. This does not give its absolute value. In an invented example with v = 16 mm/s and d = 90 s, changing s from 16 to 32 mm/s lowers the age at 800 mm to 65 s. With s = 8 mm/s that point is 140 s old. If the track settles after loading, a gradient along a scan could therefore reflect variable time since loading. For release times the reference has to be the trailing limit of contact at each site. A wheel centre passing the site does not establish release.

The experiment used three loads with three runs per load. The paper references an undisturbed stretch at the start of each pass when estimating bed level. This is a spatial baseline. It cannot establish the pre-contact height at every later point. The [archive README](https://github.com/viniciusares/wheelruts-lidar/blob/main/README.md) points to a compressed dataset. We did not open it or extract measurements.

## Why a nearby spatial period does not register a track

The paper reports 14 grousers, a translation speed of 16 mm/s and rotation at 0.2 rad/s. For equally spaced grousers and one mark per grouser, the nominal advance per mark is

    λ₀ = 2π × 16 / (14 × 0.2) = 35.903916 mm.

The reported mean fitted period is 35.04 mm. If two ideal sinusoids with these periods start in phase, after ten nominal advances their tenth corresponding marks are 8.639 mm apart. At that coordinate their phases differ by 88.76° using the fitted period. A model can therefore have a plausible wavelength while putting very different slopes at a particular site. This calculation assumes initial alignment to illustrate accumulated phase error. The authors explicitly note that initial insertion angle was uncontrolled. The difference is not a measurement of error in a particular observed mark, and it does not identify a cause.

## Can smoothing erase a normal?

The paper describes a moving average of 15 samples. For an ideal, centred, equally spaced box of N odd samples, an input sinusoid with period λ and spacing h has signed amplitude gain

    g = sin(Nπh/λ) / [N sin(πh/λ)].

The expression follows by summing the equally spaced complex exponentials. If h/λ is an integer, every tap is in phase and the gain is one by continuity. For a height wave of amplitude a, the peak geometric tilt of the resulting sinusoid is arctan(2πa |g| / λ). A negative gain exchanges peaks and troughs. The absolute tilt alone conceals that reversal.

| Spacing in mm | Gain | Peak tilt for a 1 mm amplitude wave |
|---|---:|---:|
| Unfiltered limit | 1.000 | 10.17° |
| 0.500 | 0.927 | 9.43° |
| 1.000 | 0.726 | 7.41° |
| 2.336 | 0.000 | 0.00° |
| 2.920 | −0.182 | 1.87° |

These are **invented sample spacings and amplitude** at the reported mean wavelength. The calculation describes the filter. The actual attenuation in the experiment remains unknown. It assumes interior samples and no irregular spacing. A trailing window would also shift the phase. Geometry alone supplies no optical roughness reference.

## Decision before data access

For a fixed-site forecast require the carriage trajectories and offsets, timing of release and scan at the same point, and a measured initial surface or a bound on local variation. Keep runs together. Use position stamps to evaluate the actual filter over the actual spatial support. Verify filter placement and edge handling before comparing normals. Use the same filtering on a predicted track when the target is a filtered profile. Do not use a post-contact scan to initialize a forecast of that same scan.

The article supports a check of nominal versus fitted spacing. Its stated setup alone does not establish recovery over time, an unaffected control at the same site, or the accuracy of a registered shading normal. A second scan at another known time would be needed to measure change on the same undisturbed track.

Run `python contact/wheel_scan.py` for the [calculation](wheel_scan.py) and [output](wheel_scan.txt). The [source study](https://www.mdpi.com/2226-4310/12/1/71) provides the settings and reported period. The checks use 612 direct finite sums of sine and cosine samples plus three illustrative timing cases.

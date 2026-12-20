# The detector aperture changes what two snow readings can rule out

**The 5% exclusion did not survive the most permissive detector model.** At the documented 2.05° half-angle, all three measured ratios can come within 5% if each view can put all its weight near a different edge of its aperture. All three still exclude the flat reflection family at 1%. At 2%, two exclude it and one remains unresolved.

This is a limit on the inference from a single pair of directions. It does not show that a real detector concentrates its sensitivity at the rim, or that the model fits a whole sweep.

[Design before combining aperture bounds and measurements](https://github.com/yuanrui3/rain-and-salt-research/blob/9b89679d024df265db8ec765b3a29d01cf525f15/receiver/Plan.md) · [All exact ratio bounds and decisions](results.txt) · [Original comparison](../cross-view/Results.md)

## How much can the ratio change?

We kept the same light at 30° zenith and the same two directions. A has 45° viewing zenith and 0° relative azimuth. B has 70° zenith and 60° relative azimuth. The measured A/B ratios at 700 nm ranged from 1.137 to 1.157. A flat GGX mixture with the specified masking, Fresnel and diffuse terms requires A/B ≤ 1 at the nominal directions.

The [2021 experiment](https://tc.copernicus.org/articles/15/3921/2021/) reports a 2.05° field of view. The instrument paper it cites specifies a [half-angle of 2.05°](https://acp.copernicus.org/articles/10/2507/2010/acp-10-2507-2010.pdf#page=3). We allowed any nonnegative normalized weighting inside each cone, independently for A and B. We kept the illumination direction, flat normal and material fixed.

| Half-angle | Bounds on largest model A/B | S1 minimum error | S2 minimum error | S3 minimum error |
|---|---:|---:|---:|---:|
| 0° | 1 | 7.285–7.286% | 6.983–6.984% | 6.427–6.428% |
| 1.025° | 1.0090–1.0299 | 5.821–6.840% | 5.519–6.538% | 4.962–5.981% |
| 2.05° | 1.0551–1.0966 | 2.688–4.612% | 2.385–4.309% | 1.826–3.752% |

Error is the smallest maximum fractional adjustment of the two readings needed to accommodate the ratio, allowing a free common scale. Intervals round outward. They express uncertainty from bounding a continuous optimization problem. They are neither measurement uncertainty nor confidence intervals.

The two unresolved decisions are S3 at 5% for the intermediate aperture and S3 at 2% for the full aperture. In each case our error interval straddles the threshold. We retained the prescribed grid.

## A concrete pair of rays

The [constructive check](check_results.py) uses the first positive grid point in squared width, 1/2048, and normal-incidence reflectance one. It selects rays at 99% of the 2.05° angular radius along tangent bearings of 180° for A and 225° for B, measured from increasing zenith toward increasing azimuth. The model ratio is about 1.054943. Even for S1 the adjustment required is below 4.621%.

This example illustrates the strict compatibility result at positive width. It uses extreme detector weights and a freely scaled lobe. It is not a proposed snow material or an estimate of the actual apparatus. The comparison cannot account for footprint changes, calibration differences or scattering inside snow. It is retrospective on three previously examined specimens.

## Verification

The [geometry solver](cone.py) encloses all rays with a 12 by 12 grid in the tangent plane, keeping 132 cells for each nonzero radius. Integer bounds at 39 decimal places cover the angular constants and square roots. The calculation uses 2,048 intervals of squared width. A separate [vector implementation](verify.py) checks cell limits, interior and rim rays, 7,200 directed denominator calculations and both extrema. It also verifies the constructive witness directly. The [scorer](study.py) recovers only the three previously released red ratios. No new source measurements were selected.

Run from the repository root with Python and NumPy.

```sh
python -B receiver/test_study.py
python -B receiver/study.py
python -B receiver/check_results.py
```

The middle command verifies the geometry before computing the report. In the record, a witness or bounding cell is identified by the squared-width index, A index and B index. Ray zero is the centre. The remaining rays follow increasing bearing starting at zero degrees. A cell index refers to the filtered grid in increasing x then y order. The upper cell marks an interval bound and need not correspond to an attainable ray.

Derived from [Dumont et al. (2021), PANGAEA 935028](https://doi.org/10.1594/PANGAEA.935028), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [attribution and sample selection](../snow-angle/Plan.md#source-and-geometry). We transformed the published pair discrepancies into ratios and evaluated their sensitivity to angular averaging.

# A required share of the reflected light

The [slope test](Slope.md) says at least one specular lobe has to be narrow enough for a fit. A lobe that contributes almost no light would have little practical meaning. Can we bound the amount of light coming from these lobes? For the same detector patch we can, even allowing many widths and a variable diffuse weight.

## How to read the bounds

For each specimen at 700 nm, assume some mixture fits both readings to within 5%. Each table entry gives the minimum percentage certified here, first in view B and then in A, from specular components with squared width **strictly below** the cutoff. All percentages are rounded down. The ratio column bounds A/B for the remaining specular components only. Ratios are rounded up.

| Cutoff | Broad ratio ceiling | S1 B / A (%) | S2 B / A (%) | S3 B / A (%) |
|---|---:|---:|---:|---:|
| 1/16 | 1.033653007 | 47.04 / 47.71 | 24.62 / 25.12 | 0.00 / 0.00 |
| 1/8 | 1.003749583 | 74.27 / 75.33 | 63.37 / 64.67 | 43.49 / 44.88 |
| 1/4 | 0.949860496 | 75.82 / 76.91 | 65.59 / 66.93 | 46.92 / 48.41 |
| 1/2 | 0.872042804 | 75.82 / 76.91 | 65.59 / 66.93 | 46.92 / 48.41 |

For example, in S1 at least 47.04% of the response in B must come from lobes with width α below 1/4. S3 at that cutoff has no positive guarantee from this test. The last two rows give the same guarantees because the diffuse contribution has ratio one. Once all the remaining specular ratios lie below one, a smaller ceiling for them cannot tighten this particular bound.

## Why the bound works

Let U = 1.061910368, the upper ratio at the zero-width limit. For a chosen cutoff let V be the larger of the reported broad ceiling and one. Each specular component uses one common Fresnel parameter in the two views. On the patch, the Schlick angular term is smaller in A than in B for every pair of rays, so setting F₀ to one gives an upper ratio. The common-width derivative then bounds the remaining lobes by their ceiling at the cutoff. This comparison is valid for the normalized detector averages because each directional inequality holds across every pair of rays.

Let T be 19/21 times the measured A/B ratio. The fit requires a modeled ratio r ≥ T. If narrow lobes supply a fraction b of B, summing component intensities gives

    T ≤ r ≤ bU + (1−b)V.

For T > V the fraction b is at least (T−V)/(U−V). In A the remaining terms can supply at most (1−b)V/r of the total, so the required share in A is at least 1−(1−b)V/T, using the lower bound for b. Equivalently one can bound the reciprocal B/A from below using contribution weights in A. For T ≤ V use zero.

Equality in this calculation uses the extremal ratios of a relaxed two-component problem. Those endpoints may be unattainable on physical rays and the zero-width limit need not be realized. These are constraints on modeled directional intensity under the specified angular support, not estimates of material fractions, surface area, a count of components or actual crystal sizes. They give no guarantee for a detector with a different angular response.

## Reproduction

This is a retrospective extension on the same three specimens. The [share calculation](width_share.py) checks each rounded ratio against the independent radical sign test at that ceiling and one billionth below. It checks both forms of the share bound and equality in the relaxed mixture. Run `python3 -B aperture-balance/width_share.py` from the repository root. The last columns of the output are parts per ten thousand.

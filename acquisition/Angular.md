# Can more camera views settle which way the material changed?

**Even a complete sweep of viewing directions can leave the sign unresolved if the illumination measurement misses a changing angular component.** Here is a one-dimensional construction and a check of what one existing multiview collection could support. The construction uses no measured pixels.

## Evidence available for a static test

[Oxholm and Nishino, CVPR 2014](https://openaccess.thecvf.com/content_cvpr_2014/papers/Oxholm_Multiview_Shape_and_2014_CVPR_paper.pdf#page=7) describe four objects, three environments, multiple views, manually finished laser scans and illumination probes. They note that the support obscures the underside and that angular averaging in the environment capture can soften highlights. Their [release notes](https://vision.ist.i.kyoto-u.ac.jp/codeanddata/multinatgeom/) document camera transforms, crops, masks, HDR images and a consequential intervention. The Pig object was sprayed with diffuser after Hall and before the Indoor and Outdoor captures.

That object has one documented surface condition in Hall and another in the other environments. There is no same-environment before and after pair for the spray. Additional views within a condition cannot supply it. A model could predict the missing combination under assumptions on reflectance and lighting. A direct test of the treatment effect would require a matched comparison or an independently justified transport model.

For a future static test, reserve whole views within one object, finish and environment, keeping all exposures of a view together. Check projected scan alignment, visibility and comparable radiometric units before scoring. Use only overlapping surface footprints and exclude support occlusions. Keep the scan geometry fixed. Compare a fitted conventional material and the neural material under the same measured environment. A novel-view image error can test that combined prediction. The scan alone supplies no calibrated roughness map. No archive, masks, mesh, calibration files or sample images were inspected for this documentation review.

## A controlled ambiguity

Following the [convolution approach of Ramamoorthi and Hanrahan](https://graphics.stanford.edu/papers/invrend/), consider one angular circle and the normalized integral of L(x) K(θ−x) over a turn. The light and the surface response have the forms

    L(x) = 1 + (1/4) cos x + a cos 4x
    K(x) = 1 + (1/2) cos x + b cos 4x.

Use 0 < a ≤ 3/4 and 0 < b ≤ 1/32. Both functions are nonnegative with mean one. K is even and decreases from 0 to π because its derivative is −sin x times (1/2 + 16b cos x cos 2x). We keep the site, orientation and radiometric gain fixed. This circular filter illustrates an ambiguity in a directional response coefficient. The coefficient b has no calibrated correspondence to the database optics or a GGX roughness parameter.

An illumination sensor that reports averages over intervals of width π/2 integrates the fourth harmonic to zero at **every** starting angle. Even overlapping intervals of that width miss a. Orthogonality gives the complete reflected signal

    I(θ) = 1 + (1/16) cos θ + (ab/2) cos 4θ.

Suppose the fourth coefficient of I goes from 1/256 to 3/512. These four explanations agree on every coarse light reading and every reflected view at both times.

| Explanation | a before | a after | b before | b after | Change at θ = 0 under common a = 1/2 |
|---|---:|---:|---:|---:|---:|
| Rising b | 1/2 | 3/8 | 1/64 | 1/32 | +1/256 |
| Falling b | 1/4 | 3/4 | 1/32 | 1/64 | −1/256 |
| Stable light | 1/2 | 1/2 | 1/64 | 3/128 | +1/512 |
| Stable material | 1/2 | 3/4 | 1/64 | 1/64 | 0 |

The two material trajectories in the first two rows make opposite predictions under a common reference light. Under the original lighting at each time, all four trajectories instead show the same change of +1/512 at θ = 0.

## What would settle the sign?

The observed ratio 3/2 equals the product of the lighting and material ratios. If independent calibration bounds the hidden lighting ratio in [u,v] with u > 0, the material ratio lies in [3/(2v),3/(2u)]. An upper bound v below 3/2 certifies an increase. A lower bound u above 3/2 certifies a decrease. Equality permits a tie. With genuinely unchanged illumination the ratio is 3/2. Alternatively, an interval of width π/4 centered on zero retains the fourth harmonic with multiplier 2/π. This control depends on the specified mode and phase.

Run `python acquisition/angular.py` for the rational coefficient calculation and `python acquisition/test_angular.py` for direct angular integration, shifted intervals, the finer probe and fixed-light replay. Run `python acquisition/test_angular_text.py` to check the examples against the article. The sign ambiguity is an example for these idealized measurements. It gives no estimate of error in the released panoramas, of surface change in any specimen or of a perceptual threshold.

# How much footprint mismatch can a fixed stream tolerate?

The [normal-only pass](RefineResults.md) improved lighting at 5 mm in 85 of 96 comparisons, but 71 of these improvements came with higher centre error. A single average can hide an exchange of winners nearby. Does the original analytic result survive a ±1 mm change in footprint without changing a single texture index?

## Fixed streams and support

Reproduce Original and Area from the [same encoder](RefinePlan.md) once per material and placement. The encoder always targets 5 mm. Never pass an evaluation width into it. Confirm that Site still uses the same indices as Original. Compare the same three materials, all 16 placements and both light groups at eight seconds. Keep both roughness maps, all 165 centres and the original registered sites. Reuse each material's uncompressed light as its reference. No new fit, placement selection or image acquisition.

The primary test requires Area to have **strictly lower mean squared response error over the entire closed interval from 4 to 6 mm**, for each light group at the analytic corner (0,0). Any tie anywhere fails, even an isolated equality. This exploratory tolerance is a fifth of the design width. It is not a camera calibration. Secondary counts use the same interval across all 96 comparisons. Report how many previously winning comparisons survive, any changes between exact and earlier tolerance decisions at 0 and 5 mm, and which groups have a strict advantage throughout 0 to 10 mm. Report all ties and crossing brackets. No pooled count overrides the primary test.

## A polynomial certificate

Take the computed binary64 light intensities as exact rational inputs. Shade before averaging. Use the [centred bilinear integral](../area-average/Plan.md) on each branch with side length x in units of the 10 mm site spacing. For the field of signed stamp response errors, write c for the central error, e for the sum of four axial neighbours, and d for the sum of four diagonal neighbours. The averaged error is

    c + x(e − 4c)/8 + x²(d − 2e + 4c)/64.

Form the difference of squared errors, Area minus Original, and average across lamps and centres. This produces a polynomial of degree at most four on [0,1]. Isolate every root with multiplicity using the [exact root checker](../area-average/isolate.py), with brackets at most 2⁻²⁴ wide in x. Verify open signs by Bernstein bounds. Check the tolerance interval separately by an exact affine substitution and a root count, including endpoints. Confirm the decision against the full-interval roots, refining any bracket that straddles a non-root boundary. Keep identically zero cases separate.

Directly integrate both branches over four quadrants at x = 0, 1/4, 1/2, 3/4 and 1. Require exact agreement for both individual losses at all five positions, sufficient to determine a quartic. Check RMS at 0 and 5 mm to 1e−12 against the earlier archive, including its 1e−12 RMS tie rule. Check decoded bytes independently. Withhold conclusions on disagreement. Certificates concern stored numerical intensities under the stated interpolation, without a claim of device equivalence or perceptual quality.

Run `python -B hodge/test_width.py` on fixtures. After publication run `python -B hodge/width_score.py`.

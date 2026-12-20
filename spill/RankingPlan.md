# Can the roughness ranking survive a change of material?

## Retrospective question

The [storm comparison](../penalties/stages.txt) already shows greater RMS roughness drift for the higher interaction weight with both the original network and its base. The continuous result depends strongly on one storm. A pointwise [response bound](ResponseResults.md) does not settle a comparison between two RMS values.

Keep the four inputs from each pair, the frozen reference masks and both fitted predictors. Vary only the material law. Ask whether **every nondecreasing quadratic roughness law in the class below** gives the same strict ordering over all 164 pairs with continuous frost. Allow a horizontal tangent. Repeat for bytes and for the larger class without the monotonicity condition. Repeat all four cases omitting pair index 30 only from scoring, as in the original analysis. Freeze this plan before computing the new moments. The eight comparisons reuse inspected inputs. No new storms, refitting choices or holdouts.

## Vary the response at fixed sites

In place of the neural correction at one coordinate, let the raw correction be affine in frost f in [0,1], bounded by ±1.5 throughout. If m is the reference support, the roughness becomes

    0.09 + m f ((1−f) A + f B),

where A and B can independently range from 0.18 to 0.66. These are 0.42 plus 0.16 times the correction at 0 and 1 respectively. The outer roughness clamp stays inactive. Each site may have its own A and B, fixed across all storms, histories, schedules and predictors. This is a family of alternatives to the trained material. No assumption that a network is affine, and no fitting to measured appearance.

Write k=B/A−1. Exactly −8/11 ≤ k ≤ 8/3 is attainable. The derivative in f is m A (1+2kf), so a nondecreasing law for every mask requires k ≥ −1/2. Use A=0.66 for negative k and A=0.18 otherwise when constructing a witness, with B=A(1+k). These choices realize every allowed ratio. At k=0 separately verify the archived base A=B=0.42.

## One polynomial for the entire ranking

For each arm and storm, apply the same signed interaction as [the article](../PAPER.md), namely late wet minus late dry minus early wet plus early dry. Let X be that interaction for m f and Y for m f². Drift at this site is A(X+kY). Thus the mean squared drift difference, higher weight (`both`) minus lower weight (`main`), divided by A², is

    Q(k) = Δmean(X²) + 2k Δmean(XY) + k² Δmean(Y²).

Equal inputs and masks across surface coordinates are required and must be checked. For site-dependent laws the pooled difference is the average of A²Q(k) over sites. Strict positivity on the interval is necessary and sufficient for a strict increase for every admissible collection of laws. A single minimizing law reused at all sites witnesses any failure. The reverse holds for strict decrease. This is an ordering test, not an optimization of the unscaled physical gap over A.

Obtain each minimum and maximum from the interval endpoints and the stationary point if in range. In a tie choose the smallest k. Use rational arithmetic on the archived pipeline's binary floating point inputs interpreted exactly, after computing each f and m. Retain every zero. Classify the interval as strictly positive, strictly negative, both signs, identically zero, or one sign with a zero. Report the coefficients, both extreme values and attaining ratios, and the RMS of each arm under each witness. Report very small differences even when they change sign. These classifications concern the stored numerical inputs. They are not precision guarantees for refits on other platforms.

## Independent checks

Reproduce the existing [stage data](../penalties/stages.py) without changing preprocessing, rounding, the four-cell order, fitting or folds. Use that implementation's pipeline order for the primary frost calculation. Require agreement with the original continuous and byte base RMS and gated RMS values to 10⁻¹⁰, including the omission. Independently reconstruct frost and masks via the ordinary surface functions in [the earlier verifier](../penalties/verify_stages.py). Check exact equality of the reference coverage values across schedules, equal scalar inputs across sites and 164 complete pairs before omission. Stop on any discrepancy above 10⁻¹² for inputs or on a different byte.

Run `python spill/test_ranking.py` for invented examples. No data from the 164 pairs enter those tests. The reference implementation uses direct substitution at the stationary point. A second test determines whether each sign can occur from the discriminant and endpoint values. It also compares coefficient recovery at three ratios with explicit polynomial expansion.

Independently recover Q from direct signed predictions at k=−1/2, 0 and 1. Check coefficients and direct witness scores against the original calculation to 10⁻¹². Confirm classifications using exact sign tests on the quadratic, including endpoint zeros, constant polynomials and tangency. Include hand controls for an interior reversal, a restriction that removes a reversal, a zero mask and heterogeneous coordinates. If a decision changes under the second arithmetic path report it as sensitive and withhold a robust sign claim. Do not infer a player-visible difference, a ranking for nonlinear corrections outside this class, or a causal training effect.

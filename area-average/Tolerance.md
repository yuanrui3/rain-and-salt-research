# How closely must the two measurement widths agree?

The [matched-area result](Results.md) compares two paths. The table wins throughout when the prediction and reference widths agree. When point predictions face a widening reference, the neural material eventually wins on both channels at both times. This leaves an operational question. If the actual widths are uncertain, how tightly must they match to keep the original table lead? We want a guarantee that applies at every nominal width in the tested range.

## The claim to test

Freeze this follow-up before computing the two-width polynomial or inspecting any off-path scores. Reuse the exact [original design](Plan.md), fields, scoring, branch alignment, interpolation, active times, null controls and 165 sites. Use only the previous fit procedure and reported samples. No camera, image or field calibration is introduced.

Let p be prediction width and q reference width, both in [0,1] grid spacings. The two methods always use the same p. At each setting, p and q are common to all sites, times, channels and branches. Keep square centres fixed. Let G(p,q) be neural minus table mean squared error for each active comparison. A strict table win means G > 0.

**Primary.** Find the largest guaranteed tolerance on the absolute difference between the two widths, expressed as a supremum. At radius r, certify all four strict table leads for every |p−q| ≤ r, or supply an admissible pair with a nonpositive gap on at least one comparison. Report which channel, time and direction of mismatch first prevent the guarantee. A tie already prevents strict preference. We have no hypothesis about the limiting nominal width.

**Secondary.** Give the four individual tolerances for each one-sided strip, separately for p ≤ q and p ≥ q. Also ask for the smallest tolerance permitting one *common* pair to give four simultaneous strict neural wins. One pair of widths must work for all four comparisons. Do not combine four different witnesses into a joint one. For every certificate and witness report whether it reaches a boundary of the width domain. Keep null checks and compare both methods to omission over the full square. If a strict omission comparison cannot be certified, report the failure and any witness without retuning.

## Proposed calculation

Work with rational coefficients throughout. For site vectors P and Q from the two models and T from the reference, average each on its own prescribed width, then use

    G(p,q) = mean [(P(p) − Q(p)) · (P(p) + Q(p) − 2T(q))].

The bivariate polynomial has total degree at most four and degree at most two in q. Recover the previous matched and reference-only coefficients by setting q = p and p = 0. Check the origin, the null times and branch and method exchange as before.

First bound the sign of the partial derivative with respect to q over the unit square using the tensor product Bernstein basis. If strictly negative or positive everywhere, the extreme for fixed p occurs at a permitted endpoint of q. The endpoints on a strip are piecewise linear in p. Substitute them exactly and certify the resulting univariate polynomials on closed intervals. For simultaneous strict wins, endpoint reduction is valid only when all four derivatives have the same direction. Otherwise require a proof on the whole strip or report an unresolved result.

Allow exact subdivision to depth 12 in each dimension if a global derivative certificate fails. A box with coefficients of mixed signs is inconclusive. If monotonicity remains unresolved, report the uncertified cases and any explicit witnesses. Do not treat a grid of numerical signs as a certificate. An error gap of exactly zero must stay a tie. When a tolerance cannot be bracketed, report the widest certified lower bound and tightest verified upper bound encountered, with the gap labelled unresolved.

## Required checks

* Use a dyadic tolerance grid of step 2⁻²⁰. Check both endpoint radii first. For each resolved finite transition give adjacent grid radii straddling it, with a certified region on one side and a rational witness on the other. If strict table preference holds through radius one, report the full range. Preserve equalities and never move a threshold to obtain a strict sign.
* Rebuild averages by direct quadrant midpoint integration of each branch for all 25 combinations of prediction and reference widths in {0, 2.5, 5, 7.5, 10} mm. Check the exact loss differences against evaluation of the bivariate coefficients, and re-evaluate every reported witness with exact quadrant integration.
* Verify every strict polynomial bound independently by exact root counting or Bernstein subdivision, including endpoints. For a joint exclusion use the union of roots across all four endpoint polynomials, or a direct certificate that at least one gap is nonnegative on each part of the interval. Verify repeated roots, endpoint ties, mixed derivative signs and cases in which each method can win separately but there is no joint witness on invented inputs before scoring.
* Retain the direction and magnitude of a mismatch. An upper bound on the necessary precision is a sensitivity result for these particular synthetic fields. It is neither an estimate of a camera calibration error nor a threshold for perceptual quality.

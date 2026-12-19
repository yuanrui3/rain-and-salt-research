# Separating surface phase from sampling locations

This prospective design addresses the [assignment limitation](Transfer.md) without changing an earlier result. It concerns the fixed four synthetic phases and four coordinate sets. It does not create new independent surfaces.

## Target and comparison

Let yᵢ(p,g) be a prespecified signed comparison for night i, phase p and coordinate set g. For example, use neural minus lookup absolute error in the weather-by-action interaction. Form the signed action contrast before the error, and average the same sites and lighting directions across methods. Keep histories, fitted models, masks, interventions and numerical settings fixed. Target the equal-weight mean across all 16 combinations for each night, then across nights. Preserve the original assigned score separately.

## Four cells per night

Keep the original phase p₀ and coordinate set g₀. Independently choose one other phase p₁ and one other set g₁, uniformly from the three remaining choices in each dimension. Use an independent draw for each night, shared across methods, branches and repeated numerical settings. Record the assignments before any scoring. Use all four crossings of the chosen settings. No selection based on render quality, values or failures.

A simple average of those four cells weights each original level by one half, although its target weight is one quarter. Instead use

    ( y(p₀,g₀) + 3 y(p₁,g₀) + 3 y(p₀,g₁) + 9 y(p₁,g₁) ) / 16.

Each of the three alternative phases has probability 1/3 to appear. The same holds for each alternative grid. Independence makes the inclusion probability 1/9 for any specified pair of alternatives. Multiplying by the weights above gives expected weight 1/16 for every cell, conditional on the fixed outcomes. This is an application of [Horvitz and Thompson's inverse inclusion probability estimator](https://doi.org/10.1080/01621459.1952.10483446).

To examine sensitivity within a night, retain the individual differences from changing only phase or only grid at the original setting, and the difference of phase differences between the two grids. They concern the sampled changes. A single draw does not give all effects for a night.

## Verification and limits

Check the coefficients by exact enumeration of all 16 possible anchors and all nine draws per anchor. Check the equal-weight alternative as a negative control. Verify the same calculations independently by inclusion counts. Use no outcomes. Before an actual experiment, specify the measured response, missing-cell handling, randomization seed, tolerances, uncertainty method and whether full enumeration is affordable. Three extra cells per night save evaluations relative to 15 extra cells but introduce sampling error. Equal expectation does not guarantee a precise estimate. Missing cells must not be silently replaced or dropped. No new transfer or performance result follows from this proposal.

The [uncertainty calculation](Variance.md) shows why one random crossing cannot estimate its own variance without more assumptions. Two independent crossings allow a variance estimate conditional on the nights and fixed cell values.

## Exact check of the proposed weights

For each possible original cell, we enumerated all nine pairs of alternative levels. The 144 layouts give 256 expected coefficients, one per anchor and target cell. Each equals 1/16 in exact rational arithmetic. For comparison, the equal-weight mean assigns 1/4 in expectation to the original cell, 1/12 to each cell differing on one factor, and 1/36 to each cell differing on both. The equal-weight mean can still be correct for particular responses.

| Relationship to the original cell | Number of cells | Inclusion probability | Weight when included | Expected weight |
|---|---:|---:|---:|---:|
| Original | 1 | 1 | 1/16 | 1/16 |
| Only phase changes | 3 | 1/3 | 3/16 | 1/16 |
| Only coordinate set changes | 3 | 1/3 | 3/16 | 1/16 |
| Both change | 9 | 1/9 | 9/16 | 1/16 |

Run `python -B availability/crossing.py` for the [enumeration](crossing.py) and [coefficient report](crossing.txt). These are design properties. We have no measurements for the unobserved cells.

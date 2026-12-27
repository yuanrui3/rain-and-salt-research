# One random lamp or nine simultaneous lamps?

We compared two ways to store a synthetic windshield material. The [compact encoding](../PAPER.md#can-a-smaller-material-preserve-the-effect-of-an-action) stores three basis maps relative to clear glass, using 73,896 bytes per tile. The full encoding uses 393,600 bytes for sixteen maps. Each predicts the change in diffuse light from staying parked to idling with automatic defrost.

**With one lamp drawn uniformly, compact had lower expected squared error at all 16 grid positions.** The [original test](DefrostLightResults.md) still failed. Compact lost 16 of the 144 individual comparisons, including 11 under the overhead lamp.

**Lighting all nine directions at once reversed the ranking at 11 of 16 positions.** The total intensity stayed at one. Drawing one lamp at a time measures the average of squared errors. With simultaneous lighting we first average signed errors, then square the result at each observation. Opposing directions can cancel in the second calculation.

The grid position gives the column and row inside a 4 × 4 compression block. The [physical sites](AlignmentResponsePlan.md) stayed fixed when the grid moved. Each comparison reuses 512 synthetic nights, two weather orders and 64 sites per tile on eight tiles.

We asked how far the lamp probabilities could move from equal shares before compact lost its strict advantage at even one grid position. The first break occurs at **(1, 3)** after moving **18.979504%** of the probability mass. The position with the narrowest average lead, (3, 3), withstands a much larger change. The spread of the individual lamp errors matters as well as their mean.

## One change that reaches the boundary

Draw a single lamp for the comparison, independently of the site, weather, night and action. Use that lamp for both methods. Initially each of the nine directions has probability 1/9. Move the entire share of 75+X and part of the share of 75−X to 75+Y. Leave the other six shares unchanged.

| Target at (1, 3) | 75+X | 75−X | 75+Y |
|---|---:|---:|---:|
| Lose strict advantage | 0% | 3.242718% | 30.090615% |
| Equal expected error | 0% | 3.242429% | 30.090904% |

For each of these distributions only (1, 3) reaches the specified boundary. A further small transfer from 75−X to 75+Y after equality makes compact worse there. The [exact probabilities](lamp_laws.txt) govern all comparisons. Percentages are rounded.

## All grid positions

A gap is compact minus full squared error in the predicted change from parking to idling with automatic defrost. Negative favors compact. Strict advantage ends at a gap of −10⁻¹² under the original numerical margin. Equality occurs at zero. The two probability columns give the least probability mass that must move, also called the total variation distance. At five positions, even the least favorable single lamp leaves compact strictly ahead. The last two columns show the simultaneous gap and the difference in directional error variance. The three gap columns use the same scale. Values are rounded independently.

| Grid position | Uniform gap × 10⁹ | Lose strict advantage | Equal expected error | Together gap × 10⁹ | Variance gap × 10⁹ |
|---|---:|---:|---:|---:|---:|
| (0, 0) | -43.8553 | 87.287590% | 87.291122% | 0.1321 | -43.9874 |
| (0, 1) | -53.1785 | 64.544065% | 64.550748% | 0.6837 | -53.8623 |
| (0, 2) | -117.4272 | 87.357666% | 87.360914% | 0.1374 | -117.5646 |
| (0, 3) | -110.4180 | 87.785099% | 87.786325% | 0.2627 | -110.6806 |
| (1, 0) | -109.2488 | 87.650487% | 87.652172% | 0.2144 | -109.4632 |
| (1, 1) | -136.1256 | Unreachable | Unreachable | -0.0302 | -136.0954 |
| (1, 2) | -199.8453 | Unreachable | Unreachable | -0.2695 | -199.5757 |
| (1, 3) | -67.1732 | 18.979504% | 18.979793% | 0.3315 | -67.5047 |
| (2, 0) | -79.0102 | 86.018773% | 86.020740% | 0.4258 | -79.4360 |
| (2, 1) | -149.5380 | 88.581331% | 88.582397% | 0.0840 | -149.6220 |
| (2, 2) | -153.5087 | Unreachable | Unreachable | -0.3162 | -153.1925 |
| (2, 3) | -67.6407 | 85.266540% | 85.269265% | 0.3879 | -68.0287 |
| (3, 0) | -77.3431 | Unreachable | Unreachable | -0.0372 | -77.3059 |
| (3, 1) | -191.0215 | Unreachable | Unreachable | -0.1814 | -190.8401 |
| (3, 2) | -143.3787 | 88.466250% | 88.467168% | 0.1342 | -143.5129 |
| (3, 3) | -32.0765 | 41.098931% | 41.100996% | 0.1488 | -32.2254 |

## Why the ranking changes with all lamps on

At a fixed site and history, let e be the predicted action response minus the reference response for one lamp. With all nine lamps on at 1/9 intensity each, linear light addition gives the average of the nine signed errors. The identity

    mean(e²) = mean(e)² + variance(e)

holds before averaging over sites and histories. Compact reduced directional error variance at all 16 positions. That reduction outweighed its larger simultaneous loss at 11 positions. In the remaining five it improved both terms. There were no ties or uncertain categories under the 10⁻¹² margin.

Usually, single-lamp squared errors cannot recover the cross terms. Here the archive records no negative or near-zero endpoint projections. All signed and clamped losses agree. Each pair of opposite lamps cancels its horizontal component, so the average direction is vertical with length

    c = (1 + 4 cos 45° + 4 cos 75°) / 9 = (1 + √2 + √6) / 9.

For both methods the simultaneous loss equals the overhead loss times c², approximately 0.292045. This explains why the simultaneous ranking follows the overhead lamp. We kept total intensity fixed and did not rescale the vertical component to one. Shadows, clipping or nonlinear camera processing could invalidate this calculation.

The [simultaneous calculation](TogetherPlan.md) followed inspection of the random-lamp result. The [checks](test_together.py) include a constructed case where clipping breaks the identity for the overhead multiplier. Interval bounds cover decimal rounding and the square roots. They do not cover errors in the underlying simulator.

## Why a smaller transfer cannot work

Let d be the total probability added to lamps whose shares increase. Exactly d must also be removed elsewhere, so d is half the sum of absolute changes. Added probability contributes at most d times the largest gap. To maximize the net increase, minimize the contribution removed. Each donor has at most 1/9 available. If a larger gap donates while a smaller gap has probability left, switching that donation to the smaller gap can only improve the objective. Empty the smallest gaps first and send everything to a largest gap. Both bounds are then attained together. A single recipient has capacity 8/9, enough for any possible distance from uniform.

The resulting maximum is linear between consecutive multiples of 1/9. We [checked](test_lamp_laws.py) the saved distributions against every subset of donors at those multiples, then interpolated to each threshold. Taking the smallest distance over positions answers when the first position can lose. It does not require all positions to lose together.

This [retrospective calculation](LampMixPlan.md) uses the [printed clamped losses](defrost_light.txt) only. The transfer distances concern one lamp selected per comparison. The simultaneous calculation uses exactly the symmetric arrangement above. The uniform starting point has no outdoor calibration. The results cannot predict a viewer's judgment or performance at untested directions.

From the repository root run `python -B texture/test_lamp_mass.py`, `python -B texture/lamp_laws.py` and `python -B texture/test_lamp_laws.py`. The middle command prints the exact table.

Run `python -B texture/test_together.py` for the constructed lighting checks and `python -B texture/check_together.py` for the [interval calculation](together.py) and table verification.

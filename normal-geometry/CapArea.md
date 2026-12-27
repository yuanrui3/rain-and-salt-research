# How much of the high sky reverses the drift ranking?

A lamp directly overhead gave the opposite ranking to the hemisphere average in one [fixed lamp comparison](FixedResults.md). How representative was it?

**Only 1.709665% of the solid angle within 45° of vertical gave more drift at the higher weight in that comparison.** The case uses continuous frost and omits storm pair 30 from scoring, without refitting. With all pairs, the higher weight increased drift everywhere in the cap for both continuous and eight-bit frost. The eight-bit comparison without pair 30 also increased everywhere. This retrospective calculation quantifies the one mixed case.

A direction here specifies one distant lamp shared by all histories, sites, schedules and storms. We compare mean squared changes in the wet-first minus dry-first diffuse response when an update moves. Every tested normal faces every direction in the cap. Uniform solid angle gives equal weight to equal patches of the unit sphere. A uniform grid of projected coordinates would overweight directions far from vertical. The fraction is a geometric description. It does not estimate local sunshine, the fraction of players seeing a difference or the response under [simultaneous illumination](Sky.md).

## Bounding the fraction

Write the unit lamp as (x,y,1) divided by its length. The cap projects to the unit disk. The positive denominator leaves the sign of the higher-minus-lower gap unchanged. For each of the two [archived matrices](fixed.txt) let q be the corresponding quadratic numerator. Its [truncation allowance](FixedLampPlan.md) is ε = 224 / 2⁸⁰. Thus q > ε implies an increase and q < −ε implies a decrease. To bracket the increase region, integrate the positive sets of q − ε and q + ε separately.

Both sets are ellipses wholly inside the disk. The [calculation](cap_area.py) completes the square, expressing a point as (x₀ + u, y₀ + mu + v) with u²/U + v²/V < 1. The enclosing rectangle has half widths √U and √(V + m²U). Checking its farthest corner guarantees t = x² + y² < ½ throughout. For uniform area on this ellipse, odd powers in u or v average to zero by reflection, and integration on a rescaled disk gives

    mean(u²ᵖ v²ᑫ) = Uᵖ Vᑫ (2p)! (2q)! / [4ᵖ⁺ᑫ p! q! (p+q+1)!].

The solid angle element is (1+t)^(−3/2) dx dy. The ratio of successive term magnitudes in its binomial series is at most 3t/2 < 1. Truncation through degree seven in t bounds the mean from below and degree eight bounds it from above. Multiply by the area π√(UV) and divide by the cap solid angle π(2 − √2). All polynomial operations use rational numbers. Integer square roots enclose each remaining radical between consecutive multiples of 10⁻²⁸.

Both reconstruction paths give bounds strictly between **1.70966525% and 1.70966527%**. These bounds concern numerical error for the recovered inputs. There is no statistical precision claim. The [test](test_cap_area.py) checks those inequalities before formatting. Independently, each azimuth intersects the positive region from the origin to a positive quadratic root r. Averaging 1 − 1/√(1+r²) over azimuth and dividing by 1 − 1/√2 agrees with both enclosures at 256 and 2,048 evenly spaced azimuths. The quadrature is a cross-check. The bounds come from the polynomial integrals.

## How much weight does one storm need?

Pair 30 originally carried 1/164 of the score, about 0.61%. Give it a fraction p between zero and 1/164, splitting the remaining weight equally among the other 163 pairs. Keep both fits unchanged. Write A for a mean square over all 164 and B for the mean square without pair 30. The pair contributes 164A − 163B by itself. The new mean square is

    (164p) A + (1 − 164p) B.

Apply this to squared scores or to the gap matrices. Interpolating root mean squares directly gives a different answer.

**With continuous frost, 0.10% is enough to change the hemisphere ranking while the high lamps still disagree.** At that weight, the higher training penalty increases hemisphere drift. Its squared drift gap is positive directly overhead (+0.163358 trillionths) and negative for a lamp along (−0.327, 0.455, 1) normalized to unit length (−0.246703 trillionths).

The [independent check](test_pair_share.py) uses the [hemisphere scores](lamp.txt) and [directional matrices](fixed.txt) on both paths. Two different transitions appear.

* The hemisphere mean squares cross between 0.079860% and 0.079861%. We bracket each exported root mean square by half a final decimal place before squaring. This bounds rounding in the archive. The crossing is an algebraic equality. The original RMS decision tolerance still applies, and the example at 0.10% clears it.
* Through 0.11245583%, the tilted lamp above still gives a decrease and the overhead lamp gives an increase. From 0.11245584% through the original share, **every** lamp in the cap gives an increase. The narrow gap between those bounds is unresolved. We located the transition numerically, then checked the endpoints with rational arithmetic. For the lower interval, check both directions at both ends. For the upper interval, subtract the truncation allowance times the identity from both endpoint matrices and check that all three elimination pivots are positive. Every intermediate quadratic is a convex combination. No lamp grid is required.

For eight-bit frost, 164 times the full matrix equals 163 times the omission matrix exactly in the archived integer reconstruction on both paths. The positive sign survives throughout the range, including the rounding allowance. This equality concerns the difference between fits. It does not say the pair had zero drift.

We can recover the magnitude of the drift on pair 30 alone. For each fit, square the archived hemisphere RMS scores, multiply the full score by 164 and subtract 163 times the omission score. Take the square root only at the end. The result in millionths of a unit response is **226.756 and 226.756** for the lower and higher weights with byte frost, compared with **139.184 and 180.859** with continuous frost. The two byte values agree to the reported precision. To check rounding, the lower endpoint uses the smallest full score and the largest omission score. The upper endpoint reverses both choices.

The weights were chosen after inspection. This calculation describes the influence of a single pair in the score. It cannot tell us what would change if training omitted that pair.

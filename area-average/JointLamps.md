# Can lamps that agree separately reverse the ranking when switched on together?

The [light-response study](StormResults.md) scored twelve probes separately. Ten probe directions showed greater drift under the higher training weight. Within each of two lamp groups the mean square also increased. A weighted average of *errors* cannot reverse a unanimous direction. A sensor receiving the lights together combines *signals* first. The cross terms between lamps could change the answer.

This is a retrospective mathematical diagnostic of published inputs. We select two subsets by the already public single-lamp signs and ask a new question about their joint signal. This cannot estimate performance on new lighting. The [earlier windshield study](../display/Scope.md) concerned absolute errors and assignment of lights across nights. Here one common mixture applies to every storm, site, method, schedule and history. We use squared drift, which admits a quadratic calculation.

## Scope and primary question

Publish this design before computing any off-diagonal storm scores or mixed signals. Reproduce the [original records](storm.txt). Freeze all 164 pairs, all 16 resolved sites, original packed frost, original coverage and timing, the main and both fits and all twelve intensity arrays. Use the pre-display linear intensity without tone mapping. Do not fit or select anything new. Report the two groups separately. Do not search over storms or subsets of sites.

The **primary sets** are the seven planar lamps 2–8 and three off-plane lamps 9, 10 and 12. These are precisely the directions in their respective groups where the higher weight increased packed resolved RMS drift by more than 10⁻⁹. Verify those signs and the two omitted signs before computing mixtures. For each set, determine whether any common mixture gives the higher weight *less* mean squared drift. Report both sets even if they disagree.

A mixture is any nonnegative vector of lamp weights summing to one, including pure directions and faces with some zero weights. For each pair and site, let D be the vector of twelve signed intensity drifts in [the original order](StormLighting.md). Set

    G = mean(D_high D_highᵀ) − mean(D_low D_lowᵀ).

The change in mean squared drift with simultaneous lights is wᵀ G w. The change when separately measuring squared drifts and then averaging with the same weights is the weighted mean of the diagonal. Never take a square root before subtracting these two mean squares. For each extremizing mixture also give the separate scores and the two RMS drifts to put the gap in context.

## Required reports

* For each primary set report the exact minimum and maximum, weights attaining them, and the uniform mixture. Classify the minimum as strictly negative, exactly zero or strictly positive. A zero minimum means a tie is possible. Only a negative minimum answers the primary question affirmatively. Retain the original 10⁻⁹ RMS guard as a separate diagnostic at each witness. A smaller signed difference is not evidence of a visible change.
* Repeat on all eight planar and all four off-plane lamps, including 1 and 11. Opposing pure directions are known in advance here. Report whether mixing can go beyond the best or worst individual direction. Separate this control from any new reversal among individually agreeing lamps.
* As a secondary diagnostic, use the same lights and sets for the error in the weather contrast against the fixed target, including both schedules equally. Compute the gap matrix using the per-schedule error vectors. Evaluate it at every drift witness. Do not optimize for accuracy or change a set using its accuracy signs. Retain all selected lights even when conclusions differ by metric.
* For nonunique extrema use the witness with the smallest number of positive weights, then the lexicographically first tuple of active lamp numbers. Report any unresolved case and preserve all negative evidence.

## Exact calculation and independent checks

Convert each binary intensity to its exact rational value **before** forming differences. Compute the two empirical Gram matrices exactly, using a shared integer denominator if convenient. Verify all diagonal RMS values against the archived per-lamp scores within 10⁻¹². Any exact statements apply only to the saved calculation's binary inputs. Retain the existing material and independent lighting checks. No assumption of positive semidefiniteness applies to a difference of Gram matrices.

Enumerate every nonempty support in each set. At an extremum interior to a face the restricted gradient is constant across active coordinates. Solve Gₛw = λ1 with sum w = 1 on each face and retain only strictly positive solutions. A singular bordered system cannot be the only route to an extremum. If it has an interior solution and a nonzero null direction (v, μ), then sum v = 0 and by symmetry μ = wᵀGₛv = λ sum v = 0. Moving along v preserves the objective until at least one weight reaches zero. Thus a smaller face realizes the same value. Include all vertices and report the number of singular systems and feasible candidates.

Require an independent exact verification, for example by eliminating the last coordinate and solving the restricted stationary equations with a separate elimination method. Re-evaluate every reported witness directly by mixing the endpoint intensities before subtracting histories or schedules, including the target for accuracy. Verify both pure and uniform mixtures, exact symmetry, simplex membership, consistency of signs, the diagonal identity and label exchange. Check against invented inputs before scoring. Include an interior minimum with positive diagonals and a negative mixed gap, a strict positive case, an exact tie, repeated identical lamps, a singular face, a boundary optimum and a case with several equally good supports. Stop interpretation on any discrepancy.

Run `python -B area-average/test_faces.py` to check the [enumeration](faces.py) on invented cases. The independent verifier must also pass before scoring.

The lamp signals are synthetic local responses. Combining them assumes linear addition with fixed total weights. This does not measure which combinations occur outdoors, human visibility or a camera's exposure behavior.

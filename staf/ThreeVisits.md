# When a third visit resolves a lighting ambiguity

[Two different normal changes](TwoVisits.md) produced the same twelve readings under six invented lamps. Keeping those lamps, we can resolve the ambiguity by adding a **third independent surface state**. A repeated state cannot do that here. Independence refers to the three scaled normals, not to the time spacing between visits.

## Four lamps suffice in this case

Select four lamps with every triple linearly independent. Let P be the four-by-three matrix of their directions. Put the three scaled normals in the columns of X. Assume all readings are strictly lit, linear and purely diffuse. The raw readings satisfy

    Y = diag(g) P X

with an unknown positive gain gᵢ for each lamp, fixed over visits. Suppose X is invertible. The following construction is a small instance of [blind gain calibration](https://arxiv.org/pdf/1512.07293#page=7). We use it to illustrate how the choice of visits affects a measurement check.

Let hᵢ be the determinant of P with row i deleted, with alternating signs. Define kᵢ the same way for Y. None of these numbers vanish under the assumptions. Removing row i and taking determinants gives

    kᵢ = hᵢ det(X) ∏ⱼ≠ᵢ gⱼ.

Consequently (hᵢ/kᵢ)/(h₁/k₁) equals gᵢ/g₁. Dividing each row of Y by that relative gain and solving with P recovers g₁ X. Normalizing each column gives the three unit normals. Within the ideal model, checking that the observed matrix has rank three checks the required state independence. In noise, a small determinant can become nonzero through measurement error alone.

## The controls

Use [the six ray representatives and the first explanation](TwoVisits.md#same-readings-different-angles). Assign gains 2, 3, 5, 7, 11 and 13 in the order (−3,−4,5), (−3,4,5), (−4,−3,5), (−4,3,5), (−5,−12,13), (−5,12,13). The earlier and later vectors are a = (−2,0,2) and b = (−2,1,2). Add c = (0,0,1). Run all 15 choices of four lamps. The other two lamps supply no information to the fit.

For each unused lamp p compare (p·b)/(p·a) and (p·c)/(p·a) computed from the recovered columns with the corresponding observed intensity ratios. These ratios remove the unknown gain. They check predictions of relative intensities only. The folds overlap and reuse the same three states.

| Third vector | Result |
|---|---|
| c | All 15 fits recovered the relative gains and directions. All 60 withheld ratios matched exactly. |
| a, b or a+b | None of the 45 fits identified all three columns up to common scale. |

A second calculation eliminates lamp gain separately in the first versus second and first versus third visit equations. The resulting eight-by-nine system had rank eight in every independent case and lower rank in every redundant case. For this particular ambiguous pair, a third state formed as a positive linear combination of a and b can also be matched by taking the same combination of the alternative vectors. A failed determinant test alone would not prove that ambiguity.

## What a perfect fit can hide

In a separate deterministic check add one intensity unit to the third visit of the highest-indexed lamp among the four used for fitting. Keep the other eleven training entries and every withheld observation unchanged. All 15 altered datasets still admit exact fits with positive gains. Both unused lamps in every fold still pass the second-to-first ratio test. All 30 third-to-first ratios fail.

The first two visits alone explain the blind spot. On each set of four lamps the ratio equations have rank four in six unknowns. The original pair and the alternative pair are independent solutions. They therefore span the null space. Both also satisfy the two unused equations, so **every** fit preserving the first two visits passes those unused equations. The third visit supplies an independent check.

## Almost repeating a visit

Replace c by a + δc for δ > 0. The determinant is δ times its original value, so exact recovery still works. Compare with the alternative u,w from the two-visit example and let its third state be u + δc. For each ray p set the alternative lamp gain to the original gain times r = (p·a)/(p·u). The first two observations match. The relative discrepancy in the third, taking the first explanation as reference, is

    δ |r−1| (p·c) / [p·a + δ (p·c)].

On the six rays the largest value of |r−1| (p·c)/(p·a) equals 13/18. Thus every discrepancy is below 13δ/18. With δ = 0.001 all are below 0.073% even though the first two normal changes remain 19.47° and 22.00°. This is an example of ambiguity under bounded measurement error. It gives no estimate of a real sensor's noise.

These are exact arithmetic controls on constructed inputs. They show why a measurement design should reserve lamps and check the extra state itself. They establish no detection threshold, noise performance, real lamp calibration or recovery of roughness. Run `python staf/test_three_visits.py` from the repository root.

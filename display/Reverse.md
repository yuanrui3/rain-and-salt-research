# Can reversing the lights recover an instantaneous material score?

**Two lights can give exactly the same displayed observations with opposite raw winners. Three lights suffice if each pair uses the same blend weight in both directions.** This is a statement about a measurement model. When linear current frames are accessible, score those directly. With controlled rendering, a repeated light after a reset is simpler than any reconstruction below.

## What the observer sees

Take one registered site, fixed surface history and fixed renderer. Write xᵢ in [0,1] for its instantaneous linear intensity under light i. Only the second frame of each freshly initialized two-frame sequence is available. If j precedes i, observe

    yᵢⱼ = (1−wᵢⱼ)xᵢ + wᵢⱼ xⱼ.

All other conditions must repeat, including the material state. No clipping, tone mapping, older history or spatial mixing is assumed. Apply the argument separately to each branch, reference and candidate. The target is the [raw absolute error](Plan.md) under each light. This analysis asks what the displayed observations alone imply without a known reflectance model.

## Why one reversed pair is insufficient

The two orders preserve the sum when their weights agree, but the difference is multiplied by 1−2w. Even knowing that the current image has greater weight leaves a scale ambiguity. Consider these two possible raw records.

| Stream | Raw pair at w = 0 | Raw pair at w = 1/3 | Displayed pair in either world |
|---|---|---|---|
| Reference | 1/2, 1/2 | 1/2, 1/2 | 1/2, 1/2 |
| A | 5/8, 5/8 | 5/8, 5/8 | 5/8, 5/8 |
| B | 9/16, 7/16 | 11/16, 5/16 | 9/16, 7/16 |

A has raw error 1/8 under either light. B has error 1/16 in the first world and 3/16 in the second. Repeating the example on both surface histories preserves this reversal. Even an observer given the order labels and a shared unknown weight across all streams cannot always recover the raw winner. A related loss of order information under averaging arises in [Jin et al.](https://openaccess.thecvf.com/content_cvpr_2018/papers/Jin_Learning_to_Extract_CVPR_2018_paper.pdf). Here the order is known.

## A third light provides a checkable design

Record the second frame for all six ordered pairs of three distinct lights. For each unordered pair assume only wᵢⱼ = wⱼᵢ. The weights may differ across pairs, sites and renderers. Adding the two displayed values cancels the weight.

    Sᵢⱼ = yᵢⱼ + yⱼᵢ = xᵢ + xⱼ
    xᵢ = (Sᵢⱼ + Sᵢₖ − Sⱼₖ)/2

This works even at equal blending. Reconstruct the reference and candidates separately, then compute the score. Averaging the displayed errors first discards the signed information required for cancellation.

More generally, a perturbation that preserves every measured sum must change sign along each edge of the light graph. An odd cycle forces that perturbation to zero throughout its connected component. A bipartite component permits a free alternating offset for interior intensities. This is the standard signless incidence rank condition, equivalent to [Brouwer and Haemers, Proposition 1.3.9](https://aeb.win.tue.nl/2WF02/spectra.pdf#page=18). It describes identifiability from the **sums**. Extra assumptions on the directional differences could provide more information.

## Where the check fails

A triangle has exactly enough equations. A fourth light supplies redundant sums. For example S₁₂ + S₃₄ and S₁₃ + S₂₄ must agree. Disagreement can falsify the assumptions, but agreement cannot certify them.

Take four raw values (1/5, 2/5, 3/5, 4/5). Increase only the first by d = 1/50 in a second world with symmetric weight 1/4. Keep the first world's weight 1/4 on pairs excluding light 1. On each other pair, with D = xⱼ − x₁ in the first world, use

    w₁ⱼ = 1/4 + 3d/(4D)
    wⱼ₁ = 1/4 − d/(4D).

Both weights stay between zero and one half. Substitution gives exactly the second world's displayed values for every order. Every redundant sum agrees, yet reconstruction shifts the first intensity by d. A renderer that rejects history depending on the incoming image needs an independent check of weight symmetry.

## A conservative decision rule

If independently justified bounds give |wᵢⱼ − wⱼᵢ| ≤ δ and absolute reading error ≤ η per image, each pair sum has error at most δ + 2η. The triangle reconstruction has absolute error at most e = 3(δ + 2η)/2 per intensity. Each candidate's MAE then changes by at most 2e, so a reconstructed gap larger than 4e in magnitude certifies its sign. Otherwise leave the ranking unresolved by this bound. The bound is sufficient and can be loose. The observations alone do not set δ or η.

Run `python -B display/reverse.py` for exact checks of the examples, the cancellation identity, a failed consistency check and the error bound. These examples establish possibilities under a two-frame model. They do not establish that an engine uses these weights.

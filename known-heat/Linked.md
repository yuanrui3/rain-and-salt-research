# One shared parameter can make every contrast necessary

In the [known-trace model](README.md) the entire sequence of cold thicknesses is fixed and the initial heat gap is unknown. Two selected contrast readings can certify feasibility or contradiction. Here the initial gap is fixed. Even one scalar controlling a linked family of cold traces can make every contrast indispensable. In this extension of the [uncertain-trace example](Uncertainty.md), the ambiguity can be confined to the first two common additive inputs. Every subsequent pulse is fixed across all candidate explanations.

## Where two still suffice

Let d be the gap in heat before a step, q the colder thickness after it, and c the nonnegative damping product. The contrast is min(d,q) and the next gap is (d+c min(d,q))/(1+c). Both functions are nondecreasing in both arguments. For a fixed initial gap and fixed damping, if every q is a continuous monotone function of the shared parameter in the same direction, every contrast remains monotone in that direction. The preimage of a closed observation interval in a compact parameter interval is a closed interval or empty. Two extremal constraints suffice. This conclusion concerns the parameter interval. It assumes a fixed initial gap.

## A two-reading example with opposite responses

For example, if n = 2 and e = 1 in the construction below, the first recorded contrast rules out z > 3/8 in the unit interval, while the second rules out the remaining z ≤ 3/8. Deleting the first reading permits z = 3/4. Deleting the second permits z = 1/4.

## Opposite responses in two stages

Start at cold heat zero and warm heat one. Apply a common signed pulse, then halve positive heat only. Use the same damping at every step. Let z range from zero to one, and let 0 < e ≤ 1. Apply −ez with no contrast measurement. Cold thickness is ez, and the new gap is (1+ez)/2.

For n ≥ 1 take centers t = (j+1/2)/n, starting at j = n−1 and ending at j = 0. Put r = 3/(4n). Prescribe cold thickness q = (1−ez)/2 + et and require the thickness contrast to lie between zero and U = (1+e(t−r))/2 inclusive. The same z drives all visits. The pulse for the first center is −1/2 + 3ez/2 − et. Every remaining pulse is +e/n. The two branch histories get identical inputs within each explanation. These are algebraic probes with arbitrary signed pulses. They need not be reachable under a particular weather generator.

Choose the center closest to z. Every previous center is at least z, so its q is at least the incoming gap. That gap has therefore stayed at (1+ez)/2 until the chosen probe. At this probe the excess over U is e(r−|z−t|)/2, at least e/(8n). Every z violates a reading. At z=0 the greatest excess equals e/(8n), so this is the exact minimum uniform increase in upper limits that restores feasibility.

Drop one reading but keep the entire physical sequence. Set z to its center. Every other center is at distance at least 1/n. The actual gap never exceeds (1+ez)/2, so the contrast at every retained visit is at most U−e/(8n). Thus any proper subset is consistent, despite the single parameter and fixed nonzero damping. The separation shrinks inversely with n at fixed e. The construction gives no storage lower bound at fixed measurement precision.

## Order control

A separate follow-up reverses the probe order. Visit the centers in ascending order, adjusting the first probe pulse and replacing subsequent pulses by −e/n to realize exactly the same indexed cold functions. The first constraint requires z ≥ 5/(4n). At equality the first contrast equals its upper limit. The next gap is 1/2 + e/(4n), below the second upper limit by e/(8n). In fact the post-first gap is constant throughout that allowed range. All later limits increase while the gap cannot increase. For n ≥ 2 the entire interval [5/(4n),1] works. At n=1 it is empty. This comparison reorders the prescribed thickness probes. Realizing them changes the heat pulses.

## Checks

Exact signed stepping and fixed-parameter inversion verified 570 individual deletions across 15 lengths up to 64 and three scales. Independent affine splitting and interval clipping checked 1,530 subsets through length eight, including exact slack and half-slack controls for the complete records. Direct pulse calculations checked 216 paired order cases. No observational or engine data enter the calculation.

All statements here concern the discrete model in exact arithmetic. By contrast, when the cold trace is known, every exact saturated reading supplies only a lower bound. If all readings are saturated, the strongest of those lower bounds and the prior lower endpoint together identify a unique trajectory only when their maximum equals the prior upper endpoint. In the [two-visit illustration](README.md), the two saturated readings require an initial gap of at least 3/2. Prior upper endpoints of 5/4, 3/2 and 2 give respectively infeasibility, a single trajectory and an interval.

From the repository root run the following with assertions enabled.

```sh
python -B known-heat/test_linked.py
python -B known-heat/test_linked_order.py
python -B known-heat/test_saturation.py
```

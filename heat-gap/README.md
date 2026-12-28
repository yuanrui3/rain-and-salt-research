# How much can a pond remember after its ice disappears?

Two weather histories leave the pond with different stored heat. Both surfaces are now ice free. Could we still see the effect of the earlier weather during the next freeze?

In exact arithmetic for the [synthetic cell](../transition/cell.py), an existing difference in signed heat cannot vanish in finite time under shared bounded weather. It can disappear from the thickness reading. The [restart example](../normal-geometry/RestartGuide.md) shows a later return. Here we derive what a sequence of thickness readings alone can rule out, even with missing visits.

## A missing visit changes the answer

Suppose the initial heat gap is 0.4 mm of ice equivalent. The product of damping rate and duration is one at each of three discrete updates. Both branches get the same additive input at each update, but the inputs are unknown.

| After update | Observed difference in thickness (mm) | Possible heat gap (mm of ice equivalent) |
|---|---|---|
| 0 | Unobserved | 0.4 |
| 1 | 0 | 0.2 |
| 2 | Unobserved | 0.1 to 0.2 |
| 3 | 0.15 | 0.15 to 0.175 |

Replacing the missing reading with zero forces the second gap down to 0.1. That would make the final reading impossible. These are forward bounds using observations through each row. Later readings can rule out part of an earlier interval. The final reading, for example, requires a second gap of at least 0.15.

## The separation law

Use the same two histories throughout. Order them by initial heat, colder first. Write H₁ and H₂ for signed heat, D = H₂ − H₁ for their separation, and I = max(−H₁,0) − max(−H₂,0) for the signed difference in thickness. For ordered states, 0 ≤ I ≤ D. The difference between the positive parts of heat is D − I.

In continuous time the cell uses H′ = a − b max(H,0), with b ≥ 0. The additive term a cancels between branches, so

    D′ = −b(D − I).

Each branch solves the same scalar equation. Before a possible first meeting, −bD ≤ D′ ≤ 0. Thus a positive initial gap stays at least D(0) exp(−∫b) over finite intervals of integrable damping, which rules out that meeting. Equal starts remain equal. When both branches are frozen, I = D and the separation stays constant. While both are liquid, I = 0 and the separation decays exponentially in accumulated damping.

Writing B(t) = ∫₀ᵗ b(s) ds, integration gives

    D(t) = exp(−B(t)) D(0) + ∫₀ᵗ exp(B(s) − B(t)) b(s) I(s) ds.

A complete contrast record and known damping determine the contribution of ice to the remaining gap. An initial heat gap is still needed for the first term. A zero observation at an instant cannot establish an ice-free interval.

For one discrete update write c = b Δt ≥ 0 and u = a Δt. The solver sets H_new + c max(H_new,0) = H_old + u. Its left side is strictly increasing. Subtract the two equations to obtain

    D_new = (D_old + c I_new)/(1+c).

Hence D_old/(1+c) ≤ D_new ≤ D_old. Use this identity once per actual solver step. Applying it once over several internal steps would discard the intermediate readings and change the damping.

## Exact intervals with unknown common inputs

Assume the additive pulse u can be any real number at each positive-duration step. This relaxation allows the common weather input to change freely while damping stays prescribed. It need not be attainable from the weather generator. With a fixed weather path the intervals below are outer bounds.

Start with a possible gap interval [L,U]. Intersect the observed thickness interval with [0,U], obtaining [l,h]. For a missing reading use [0,U]. An empty intersection rules out the sequence. Otherwise the new gap occupies exactly

    [(max(L,l) + c l)/(1+c), (U + c h)/(1+c)].

To see this, any old gap D allows every next thickness difference i between zero and D. Choose the common pulse so the colder branch reaches −i before damping. The other branch then reaches D − i before damping and (D − i)/(1+c) afterward. This construction works for any absolute starting heats with that separation. Conversely the separation law requires i ≤ D.

The feasible pairs (D,i) satisfy L ≤ D ≤ U, l ≤ i ≤ h and i ≤ D. They form a convex set and the new gap is affine in the pair. The two corners (max(L,l),l) and (U,h) attain its extremes. Interpolation covers the full interval. The [implementation](gap.py) works backward from each endpoint to select predecessors, then constructs two actual heat trajectories under the relaxed law.

For a strict example of the limitation, start at heats 0 and 1 with c = 1. Without an observation, free pulses allow gaps from 0.5 to 1. A known zero pulse permits only 0.5. Additional weather knowledge can narrow the interval.

## Looking back from a later observation

As a follow-up, we can tighten the intervals at past visits using the whole record. Suppose later readings restrict the next gap to [A,B]. At a candidate previous gap D ≥ l, the possible next gaps run from (D + c l)/(1+c) through (D + c min(h,D))/(1+c). Require this interval to intersect [A,B]. Intersecting the resulting inequalities with the forward bounds gives

    [max(L, l, A, (1+c)A − c h), min(U, (1+c)B − c l)].

The [backward pass](past.py) applies this formula once per step in reverse. Any feasible continuation can start from any two heats with the required gap because the common pulse is unrestricted. This establishes exact bounds at each visit separately. It does not make arbitrary combinations of values from different visits feasible together. The vertex check compares every visit with this additional calculation.

## Checks and scope

The [audit design](Plan.md) uses only invented inputs. Run `python -B heat-gap/test_gap.py` to compare against rational vertex enumeration, including 588 two-step cases and the example above. Run `python -B heat-gap/test_cell_gap.py` to check 72 paired event updates with the published cell. The continuous check integrates the thickness term separately on each side of the phase crossing. The maximum observed discrepancy was below 10⁻¹⁰ mm on these cases.

Finite precision can erase a positive gap. For example, start at heats 0 and 2⁻⁵⁵ and apply a unit pulse with c = 1. Exact arithmetic leaves a gap of 2⁻⁵⁶. In binary64 both pre-damping sums round to 1 and the two stored outputs coincide. The nonvanishing result concerns the equations.

The variables are unrounded heat and thickness. No part of this argument recovers absolute heats, rime, roughness, visual coverage or the true history of a natural pond. The order assumption applies to common forcing after the histories differ. It need not hold during a player action applied to just one branch.

[A cooling and warming test](HeatAlignment.md) shows how identical thickness checks can miss a solver difference.

# When the starting soil range changes the required dimension

The [24-hour calculation](Width.md) lets the decoder ask about any starting excess x between zero and the capacity C = 59.4 mm. The highest of its 25 queries, 58.4 mm, exceeds the maximum after a complete warm step. Reusing that particular query list unchanged would overstate the range of a committed state.

Here we keep exactly the same forcing family, continuous forcing-only encoders, and deterministic decoding of **total runoff**. Only the allowed initial states change. A forecast must handle every combination of the starting excess and the forcing in these sets.

| Starting excess domain in mm | Coordinates for zero error | One fewer coordinate | Optimal worst-case error with one fewer |
|---|---:|---:|---:|
| [0,C] | 24 | 23 | ρλ₂₃/2 |
| [0,rC] | 24 | 23 | ρλ₂₃/2 |
| [0,45.9] | 18 | 17 | ρλ₂₃/2 |

Here ρ = 0.95 mm, r = exp(−1/48) and λ₂₃ = (1−r)r²². Each nonzero bound is approximately 0.006193 mm. The last two intervals are outer bounds from the warm update and a specified initialization rule, respectively. In the last row the largest initial storage is 90% of 135 mm and recharge starts at 75.6 mm, so the largest excess is 45.9 mm. Only nonnegative excess is considered. A real site need not realize every state in an interval or pair freely with every forecast. These are conditional mathematical results.

## Lower bounds with fixed queries

For a set of k variable corners, vary their locations in disjoint subintervals with half-widths hᵢ. Fix every other corner. Apply the [same antipodal argument](Width.md) to the k-dimensional box, scaling the coordinates separately. For any continuous encoder to k−1 numbers, two opposite perturbations share a code, and some corner i differs by 2hᵢ. Choose k+1 ordered queries that bracket the k bands one at a time. Between the two queries bracketing corner i the difference of the runoff functions changes by 2hᵢλᵢ in magnitude. The largest error is at least the smallest hᵢλᵢ/2. Restricting the encoder to fewer coordinates cannot reduce this bound.

* **After a complete warm step.** Use [56.50,58.10] for T₁ and the original bands for all other thresholds. Replace only the top query by 58.10. Keep the other 24 at C−2j−1 for j from 1 to 24. All lie in the domain since rC ≥ 47C/48 > 58.10. The lowest possible T₁ is above 56.4, the next query. Its contribution to the lower bound cannot be smallest because 0.80λ₁/λ₂₃ = 0.80 exp(22/48) > 0.95.
* **Initialization.** The first six corners are invisible because even the lowest T₆ is 46.45. Hold those six at their centers. Use [44.455,45.895] for T₇ and the original bands for T₈ through T₂₄. Use the 19 queries 45.9 and C−2j−1 for j from 7 to 24. The first two are 45.9 and 44.4. They bracket T₇ while every T₈ is below 44.4. Now 0.72λ₇/λ₂₃ = 0.72 exp(16/48) > 0.95.

In both cases the smallest weighted half-width remains ρλ₂₃. The lower bounds only need the listed finite query sets. The upper bounds below hold on the whole intervals. The new top query for a committed state may coincide with a corner. A rectified term is zero at equality, so the difference identity remains valid.

## Constructions and an in-family decoder

For exact recovery, retain all thresholds that can be visible. The lower bounds show that no smaller continuous encoding suffices. For one fewer coordinate, discard any invisible corners and apply the original two-corner code to the last two. This attains the table's error. A second decoder can also attain it while always reconstructing a member of the original forcing family.

Write δ = T₂₃−c₂₃ and α = λ₂₃/(2λ₂₄). Save m = T₂₄ + αδ along with the other visible thresholds except for the last two. The feasible values of δ given m form the interval

    [−ρ,ρ] ∩ [(m−c₂₄−ρ)/α, (m−c₂₄+ρ)/α].

Choose its midpoint d. Decode T₂₃ as c₂₃+d and T₂₄ as m−αd. Set omitted invisible thresholds to their centers. The interval is nonempty on the encoded image and the midpoint is continuous there. Its endpoints are obtained using a maximum and a minimum. The decoded values belong to their prescribed bands.

The last two corner shifts are d−δ and −α(d−δ). Their transition intervals cannot overlap because the original bands are disjoint. The lower corner contributes a signed error that reaches λ₂₃(d−δ)/2 before either upper corner becomes active. The upper corner then changes that error to its negative, monotonically. The largest absolute error is at most λ₂₃|d−δ|/2 ≤ ρλ₂₃/2. This construction answers the representative constraint left open by the first decoder.

The decoder approximates the runoff function, not all other outputs of the reconstructed history. There is no implication that other stores, intermediate water states or the best outing are preserved at the same tolerance.

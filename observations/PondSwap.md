# Four exchanges can reverse the lamp-order ranking

We started with long sweeps assigned to the 82 most humid pairs. At the original assignment every matched direction beat every crossed one with byte frost. **Four exchanges suffice to reverse all four comparisons at once.** Each exchange changes two pairs, so eight of 164 pairs receive a different duration. Three exchanges cannot reverse even one comparison.

| Matched versus crossed | Original | Largest after three exchanges | Largest after four |
|---|---:|---:|---:|
| FF versus FR | −93.715 | −11.233 | +0.193 |
| FF versus RF | −90.147 | −8.384 | +3.147 |
| RR versus FR | −90.653 | −9.641 | +1.542 |
| RR versus RF | −87.086 | −6.792 | +4.496 |

Numbers are matched minus crossed mean squared errors multiplied by a billion. Positive means the matched direction lost. For a fixed number of exchanges we ranked the gains from shortening each long measurement and lengthening each short measurement separately. We summed the best changes on both sides. A second calculation maximized the sum by tracking how many changes had been used so far.

Restricting which assignments may change gives a different picture. We allowed only pairs close to the humidity cutoff to exchange durations. Even with no limit on the number of exchanges, at least 57 eligible ranks on each side were necessary. Those 114 pairs span 33.51 percentage points of relative humidity. This is a property of the constructed assignment rule. It does not measure how accurately humidity must be sensed.

No allocation reversed the comparisons for unrounded frost. These are retrospective stress tests, with assignments deliberately chosen using measured errors.

[Separate bounds](pond-swap.txt) · [Calculation](pond_swap.py) · [Plan](PondSwapPlan.md) · [Joint assignments](PondJoint.md)

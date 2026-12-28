# One coordinate bit can reject every axial neighbour

[Plan](LinkageParityPlan.md) · [All limits and checks](linkage-parity.txt) · [Calculation](linkage_parity.py) · [Checks](test_linkage_parity.py)

Carry the parity of x + y with each record, using integer grid indices. A step to an axial neighbour flips the bit. Under the one-step constraint, requiring the same bit therefore rejects every wrong link. This works only if the tag travels with the original record. Regenerating it from a destination row hides the mistake.

Entries below are the maximum number of misplaced records among 221 sites while passing the check and preserving both complete depth histories.

| Accepted moves | No tag | Sum parity | Two axis parities | Neural 8-bit pair |
| --- | ---: | ---: | ---: | ---: |
| Axial step | 212 | 0 | 0 | 116 |
| Also diagonal step | 221 | 188 | 0 | 122 |
| Also two axial steps | 221 | 221 | 202 | 124 |

A diagonal move preserves sum parity. Keeping each coordinate parity separately catches the diagonal, but two steps along the same axis preserve both bits. On the diagonal grid a sum-parity check allowed the three-second ranking to reverse. At two centimetres even two parity bits allowed that reversal. The [output agreement test](LinkageCode.md) protected all three comparisons in each geometry while still accepting some mislinks.

These are checks on a bounded displacement model. Keep the original unique site ID whenever possible.

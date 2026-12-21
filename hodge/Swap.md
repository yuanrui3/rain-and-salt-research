# One misplaced pair can change the winner

At twelve seconds, the split code had the smallest error of three 214-byte codes on the analytic stamp with outgoing edges. We tested what would happen if an evaluator exchanged two neighbouring site records without changing a single film reading.

**Eight of the 145 eligible exchanges cost Split first place. None put it last.** Direct overtook Split in seven cases and Cosine did so in one other case. The same exchange had to apply to both comparisons. Separate tests would have missed this distinction.

[Plan](SwapPlan.md) · [Original coding experiment](Results.md) · [All scores](swap.txt) · [Independent recomputation](audit_swap.py)

![Eight links change the winner, seven in favour of Direct and one in favour of Cosine. No single link changes both wins.](swaps.svg)

Each dot is a surface site. Each link is one possible exchange, considered alone. The stamp changed the physical film at some visit for 55 pairs. Of these, 47 retained both primary wins. The other 90 pairs never had a physical stamp effect. All 145 exchanges leave each recorded thickness unchanged because the two exchanged sites have identical thickness histories on each branch. The local material varies with position even at the same thickness.

## What went wrong with the correspondence?

The [previous calculation](Rank.md) allowed any ordering of a tile’s reference values independently for each slope component. Here we exchange both components together at two horizontal or vertical neighbours in one two-by-two tile. They have the same available components at the border. Both stamped and unstamped records move together, under the same exchange for every material and all nine times.

The encoded predictions stay in their original positions. Only the evaluator’s reference records move. This is a stress test of spatial correspondence. No such error was introduced in the original study. An erroneous match may disagree with other evidence, including the bit streams that would result from encoding the misplaced reference. Equal physical histories do not validate a match. Retain and check the correspondence between site IDs and material coordinates independently. A [planned follow-up](ReplayPlan.md) separates a test of a deterministic compressor from a comparison with independent observations.

## Results for the analytic material

Every difference below is the first code’s mean squared slope error minus the second’s, in millionths of squared slope. A negative value favours the first. Each row compares one correctly registered result with the minimum and maximum over the 145 single exchanges. Extrema in different rows may use different pairs.

| Seconds | Edges | First minus second | Registered | Min | Max | Reversals |
|---|---|---|---:|---:|---:|---:|
| 12 | out | Split − Direct | −0.3246 | −1.7114 | 0.9253 | 7 |
| 12 | out | Split − Cosine | −0.3848 | −1.9476 | 0.2255 | 1 |
| 12 | out | Cosine − Direct | 0.0601 | −0.4183 | 2.1486 | 16 |
| 12 | in | Split − Direct | −0.0419 | −1.0664 | 1.1137 | 20 |
| 12 | in | Split − Cosine | 0.0249 | −0.7991 | 0.5646 | 20 |
| 12 | in | Cosine − Direct | −0.0667 | −0.7292 | 1.9067 | 16 |
| 8 | out | Split − Direct | 0.6007 | −1.2887 | 2.0148 | 7 |
| 8 | out | Split − Cosine | −1.4557 | −3.1720 | −0.6851 | 0 |
| 8 | out | Cosine − Direct | 2.0564 | 0.7210 | 3.3514 | 0 |
| 8 | in | Split − Direct | 1.8339 | −0.8783 | 2.7500 | 2 |
| 8 | in | Split − Cosine | −0.3577 | −2.3626 | 1.1610 | 14 |
| 8 | in | Cosine − Direct | 2.1916 | 1.0580 | 3.4539 | 0 |

Across the three materials and both edge conventions, **30 of 108 strict comparisons** survived every single exchange. The earlier marginal calculation could certify none. At least one pair reversed each of the other 78 comparisons. The 54 ties before contact or after clearing remained ties. No new ties appeared. Decisions use the original band of 10⁻¹⁵ in the unscaled squared metric. These counts describe one synthetic trace with repeated observations. They give no frequency of registration errors, visual threshold or probability of a ranking change.

## Calculation and verification

Write d for the first prediction minus the second and r for the reference, both measured as two-component slope changes. Exchanging reference sites i and j changes the paired mean squared error difference by

    2 (dᵢ − dⱼ) · (rᵢ − rⱼ) / 412.

Expand the squares to see that the reference-only terms cancel. There are 412 measured components over 221 sites. Absent components contribute zero. The [direct calculation](swap.py) uses this expression. A separate implementation enumerates site pairs using scalar film histories, moves both branch normals before computing their slopes and evaluates all residuals. It checks all 23,490 placement scores against this formula and the earlier marginal bounds.

Run `python -B hodge/test_swap.py`, `python -B hodge/swap.py`, `python -B hodge/audit_swap.py`, `python -B hodge/swap_figure.py` and `python -B hodge/test_swap_text.py` from the repository root. The [figure](swap_figure.py) and [text checks](test_swap_text.py) include every eligible pair.

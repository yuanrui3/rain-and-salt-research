# Keeping the same camera shift across visits changes the comparison

The neural material won all four comparisons on **27.69–27.72%** of the translation square with a common offset. If each visit instead draws an independent offset from that same square, its probability of winning all four rises to **32.31–32.35%**. The offset distribution at each visit has not changed. What changed is which offset at eight seconds goes with which offset at twelve.

We reused the [synthetic stamp comparison](../shared-shift/Results.md). At a given visit the same offset applies to both branches, both channels and every site. A win requires smaller mean squared response error on both roughness and normal vectors. These are model comparisons under specified shift laws, not estimates from camera measurements.

## How many offsets must change to move the win rate?

Allow the offsets to differ in at most a fraction d of visit pairs, keeping each visit uniform over the square. There is no additional limit on how far an offset can move within the square. A [separate check](VisitBudget.md) bounds displacement for exchangeable visit pairs. For the neural material, **one fifth is necessary and sufficient** for a ten-percentage-point change in either direction. This is an adversarial choice of which pairs to change. An independent redraw has no such targeting.

| Maximum fraction changed | Lowest possible neural win probability | Highest possible neural win probability |
|---|---:|---:|
| 0% | 27.69–27.72% | 27.69–27.72% |
| 5% | 25.19–25.22% | 30.19–30.22% |
| 20% | 17.69–17.72% | 37.69–37.72% |
| 50% | 13.87–13.93% | 52.69–52.72% |
| 100% | 13.87–13.93% | 53.67–53.70% |

Each interval encloses an extremum because the original areas have numerical bounds. The table material's four-way win probability never exceeds 0.0052% under these visit marginals. The events are not complements because the two methods can split the four wins.

## Sharp bounds from exchanges

Let A and B be the offset regions where the chosen method wins both channels at the first and second visit. Their probability masses are a and b. Let c be the mass of their intersection under the common offset. For offsets X and Y the four-way probability is P(X in A, Y in B). Its sharp range is

    max(0, a + b − 1, c − d/2)  through  min(a, b, c + d/2).

The ordinary overlap bounds follow from the two event probabilities. For the budget term, the two indicators of membership in B have identical means. A change from outside to inside B therefore occurs as often as a change from inside to outside. Each direction has probability at most d/2. Restricting the count to X in A cannot increase either directional count.

To raise c by t, select mass t from A alone and mass t from B alone. Send each selected group to an independent uniform draw from the opposite group, otherwise retain the original offset. This preserves the uniform law, changes mass 2t and adds t wins. To lower c exchange equal masses from the intersection and the region outside both events. The limiting group sizes give exactly the other two terms in each bound. Uniform area permits arbitrary subdivisions. Mixing assignments with fractional weights gives the same argument for equal-mass discrete cells.

## Verification

The [planned checks](VisitShiftPlan.md) enumerate all 256 pairs of event labelings of four cells and all 24 permutations, including mixtures that meet fractional budgets. Independent sums over archived partial sign patterns reproduce the area intervals. The first line per method gives shared and independent-redraw probabilities. Subsequent lines give d, two endpoints for the minimum, two for the maximum, and whether a ten-point decrease and increase are possible.

```
neural shared 9292497/33554432 18599461/67108864 redraw 90953265173547/281474976710656 1456586589793335/4503599627370496
0 9292497/33554432 18599461/67108864 9292497/33554432 18599461/67108864 no no
1/20 42268181/167772160 84608697/335544320 50656789/167772160 101385913/335544320 no no
1/5 29685269/167772160 59442873/335544320 63239701/167772160 126551737/335544320 yes yes
1/2 4656129/33554432 292127/2097152 17681105/33554432 35376677/67108864 yes yes
1 4656129/33554432 292127/2097152 18010437/33554432 36030995/67108864 yes yes
table shared 3131/67108864 3457/67108864 redraw 1558358189/4503599627370496 866714841/2251799813685248
0 3131/67108864 3457/67108864 3131/67108864 3457/67108864 no no
1/20 0 0 3131/67108864 3457/67108864 no no
1/5 0 0 3131/67108864 3457/67108864 no no
1/2 0 0 3131/67108864 3457/67108864 no no
1 0 0 3131/67108864 3457/67108864 no no
```

Run `python -B registration-law/test_visit_shift.py`. The derivation only uses the three areas. It does not identify which temporal coupling describes an actual camera or whether a viewer can see the differences.

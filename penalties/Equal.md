# Equal state shifts can move the frost contrast

Both histories receive exactly the same vector shift in thickness and rime. Their difference therefore stays fixed. Yet the two histories can move through different slopes of the frost curve. The [bound](Curvature.md) separates this effect from a change in the physical contrast itself.

## Fixed check

The [plan](Grid.md) specifies 18 input states and all 104,976 ordered quadruples. We used the analytic input to the material with no mask. The thickness coordinate w is thickness divided by 1.6 mm. The rime coordinate r is a fraction.

| Among the 2,774 quadruples with exactly zero physical vector drift | Packed zero | Packed nonzero | Total |
|---|---:|---:|---:|
| Continuous zero | 858 | 40 | 898 |
| Continuous nonzero | 0 | 1,876 | 1,876 |
| Total | 858 | 1,916 | 2,774 |

Packing created additional changes. The majority of the nonzero cases in this grid already changed before rounding. The largest absolute perturbation from packing over **all** quadruples was 59/10,880 in normalized units, below 2/255. No bound, quadrature, sign or affine control failed.

The first maximum at zero physical drift was 17/20. In early order the states were (0,0) and (0,1). Both shifted by (1,0), producing (1,0) and (1,1). **The maximizing example allows rime at zero thickness.** The declared grid includes such combinations. The pond solver clears rime at complete melt, so this example is a mathematical check on the map.

A smaller example stays strictly above zero thickness and uses r = 1 throughout. Start at w = 1/4 and 1/2, then add 1/2 to each. The two smoothstep contrasts are 11/32 and 5/32. Their difference times 0.85 gives a frost drift of −51/320 despite identical state shifts. This illustrates the mechanism without establishing that these states arose from one storm.

## Verification

Run `python penalties/grid.py` for the [report](grid.txt) and `python penalties/verify_grid.py` for the independent count. The first script computes frost as an integer over 5,120 and packs by exact half-up rounding. It integrates the directional derivative separately along each schedule path, splitting at saturation. It checks both sign reversals and an affine map on every quadruple. The bound and integral tolerance is 1e−10.

The second script uses rational numbers and groups paths by their vector shift. For any group of n paths there are n² ordered pairs. Summing squared multiplicities of each continuous increment counts the zero-output cases. Repeating with packed increments and joint increments yields the four cells above. The maximum packing perturbation over unrestricted quadruples equals twice the range of the single-state rounding error, since each extreme can be used twice.

The grid supplies no frequency estimate for real weather, no test of the distribution of solver trajectories and no comparison of learned material quality.

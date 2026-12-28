# One template accounts for every hybrid tie

All **76 reference and 80 neural candidates** that can tie with the opposite weather order meet the same opposing template. It represents BA on surface 10 at 225 seconds after a single solver step. Its normal comes from the reference material and its roughness from the neural model.

The affected observations span all 16 training surfaces. That breadth hides a single point of dependence on the template side. Removing surface 10 from the opposing bank eliminates every tie. Removing any other opposing surface leaves every tie. This diagnostic makes no change to the original bank.

| Permitted readings | Reference candidates with a tie | Neural candidates with a tie |
|---|---:|---:|
| Nominal, gain one | 0 | 0 |
| Independent 1% errors, gain one | 0 | 0 |
| Same gain anywhere from 0.999 to 1.001 | 70 | 70 |
| Each explanation has its own gain in that band | 76 | 80 |

Even a decoder that knows the exact gain could encounter a tie at some gains. The counts allow a different gain for each comparison. They do not establish that all ties happen at the same setting. Reversing the material sources gives no ties under any of the four conditions.

## One concrete observation

The seven bytes **61, 61, 62, 61, 62, 62, 62** fit an AB observation on surface 0 at 15 seconds and the BA template above. A hybrid AB template on surface 0 also explains them. The [report](rank-hybrid.txt) gives exact gain witnesses for both actual materials. Its tie rows list history, generating index, opposing index, matching correct index, two gains and the common bytes. Each index is 48 times the time index plus three times the surface index plus the schedule index.

For reference observations, 13 candidates can also lose all correct explanations under some perturbation. These are disjoint from the 76 that can tie, giving 89 that can force abstention. For neural observations, one of nine candidates with a coverage failure also admits a tie at a different observation. The union is 88.

The [plan](RankHybridPlan.md) and [implementation](rank_hybrid.py) compare intervals of attainable gains with explicit rounding events. The report lists pairs, generating candidates, opposing templates and surface counts on each side. The hybrid is a constructed diagnostic. Its behavior does not establish a defect in either complete material.

[One byte vector witnesses every tie.](RankReplay.md)

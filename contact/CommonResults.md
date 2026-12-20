# The same stamp depth can produce a different surface response

Two histories left **exactly the same signed depth at all 221 sites**. Both wet-area maps matched. So did the total film in each branch. Yet the effect of the stamp on analytic roughness and on shading normals differed. A prediction based only on those shared measurements must incur some error in at least one history.

[Proof and protocol published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/1a2d85746c254f31eedadf09c8491cb91baaff04/contact/SharedDepth.md) · [All measurements](common_loss.txt) · [Minimum number of readings](ProbeCount.md)

## Where the difference comes from

We started with the same [stamped and unstamped films](Plan.md) at eight seconds. Below y = 0 the film remained unchanged. Above and including that line, 63 sites on the left lost a common amount and 56 sites on the right lost another. We compared losses (0, 9) with (8, 0), in units of 1/256 mm, over the next four seconds. Moving the loss from one side to the other preserves both totals because 56 × 9 = 63 × 8.

Every upper site remained wet in both branches. A loss subtracted equally from both depths cancels in their difference. But the same increment of film can change roughness by different amounts depending on how much film was already there. The analytic formula predicts a strict decrease in the roughness response at every upper left contact site as the loss moves left.

Across 17 equally spaced histories the unstamped and stamped depth sums stayed at 637/32 and 1477/32 mm respectively. The 24 upper left contact sites all showed the predicted decrease on each of 16 increments. The smallest of those 384 decreases was 1.579868e-06, above the numerical tolerance of 1e−12. The 19 upper right contact sites had no predicted direction. Outside the upper contact sites the signed responses stayed fixed.

![Moving equal total loss from the upper right to the upper left changed the stamp's roughness effect at 43 sites while its depth effect stayed fixed everywhere.](common.svg)

The maps compare the final history with the first. The left panel shows the depth change common to both branches. The other panels show how the **effect of the stamp** changed. The 19 increases on the right are descriptive. Only the direction on the left was predicted in advance.

## Endpoint separation

We computed the stamped response minus the unstamped response in each history, then measured the RMS distance between those fields across all sites. Each normal difference contributes its squared vector length. Half the distance is a lower bound on the worse error of any one answer shared by the two histories.

| Material and control | Field | Distance | Half distance |
|---|---|---:|---:|
| Analytic | Roughness | 0.001188975 | 0.000594488 |
| Analytic | Normal | 0.000517178 | 0.000258589 |
| Linear base | Roughness | 0.000000000 | 0.000000000 |
| Linear base | Normal | 0.000000000 | 0.000000000 |
| Repeated input | Roughness | 0.000000000 | 0.000000000 |
| Repeated input | Normal | 0.000000000 | 0.000000000 |

One exact wet depth in either upper zone determines that zone's loss. Either total then supplies the other loss. The [row criterion](SharedDepth.md) confirms that one extra scalar affine reading is necessary and sufficient here. These are synthetic parameter differences. We have no evidence about their perceptual visibility.

## Why the earlier test did not expose this failure

We also checked all eight original [mask regions](ZoneResults.md), where each side dries across its full height. The table counts regions in which the observations determine the specified field for every allowed continuous loss. Both wet-area maps are always given.

| Extra readings | Signed depth | Signed roughness | Roughness given signed depth |
|---|---:|---:|---:|
| None | 0 | 0 | 8 |
| Stamped total | 2 | 2 | 8 |
| Both totals | 6 | 6 | 8 |
| One depth | 2 | 2 | 8 |
| Two depths | 8 | 8 | 8 |

All 40 decisions about signed depth agreed with those about signed roughness. In each original free zone at least one site had film in just one branch, so knowing the complete signed depth map determined the loss wherever it mattered. Restricting drying to sites wet in both branches removed that source of information. The original result therefore depends on where the loss occurs.

The [probe comparison](PositionResults.md) measures what one or two patch readings can resolve when the instrument position is uncertain.

## Reproduce

From the repository root run `python -B contact/common_loss.py` and compare with [common_loss.txt](common_loss.txt). The [calculation](common_loss.py) checks masks, totals and depth differences as exact fractions. Original rows list decisions on the three targets in table order. Step rows give the smallest decrease and unresolved count. Gap rows report distance, half distance and whether distance exceeds 1e−12.

Run `python -B contact/check_common_loss.py` for [independent event replay and null directions](check_common_loss.py), `python -B contact/test_common_report.py` for the reported claims and `python -B contact/test_probe_count.py` for the minimum-reading construction. Regenerate the figure with `python -B contact/plot_common.py` and check its colours and locations with `python -B contact/test_plot_common.py`.

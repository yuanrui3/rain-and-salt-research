# Which part of a stamp survives a gap in observation?

**Even with exact wet-area maps for both histories, only 1 of 97 drying scenarios had a unique remaining stamp effect.** One depth reading at the initially deepest stamped site resolved all 97 cases at the finest tested precision. That works because the same amount of film disappears everywhere until a site runs dry.

[Design published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/082fe7ae5f3dab7f08be159f2e7a2ae864ef8dad/contact/ReturnPlan.md) · [Every score and witness pair](return_loss.txt) · [Original stamp and wash](README.md)

We kept both film maps at 8 seconds. A stamp occurred on one branch only, followed by a wash on both. During the next four seconds, each of 221 sites lost k/256 mm of film, clipped at zero. We tried every integer k from 0 to 96. The target is the stamped value minus the unstamped value at each site after drying.

![Both histories without a stamp are dry. Both stamped surfaces retain film at the same 56 sites, but each site carries less film in the second row.](return.svg)

For losses 64 and 95, the same 56 stamped sites stayed wet and every unstamped site was dry. The stamp responses differed by 31/256 mm on those 56 sites. A predictor given the two masks must return the same answer in both cases. By the triangle inequality it must miss by at least 0.030478 mm RMS on one of them. These two losses attained the largest within-class distance for film and roughness. For normals the most separated pair was 32 and 63.

## What information helps?

Each row groups scenarios with identical observations. The three error columns give the **minimum RMS error** under equal scenario weights, computed by averaging the signed target fields within each group. We sum squared normal components before averaging over sites and scenarios. Film errors are in mm. A unique case is one whose observation specifies the whole signed film field.

| New observation | Groups | Unique cases | Film | Roughness | Normal |
|---|---:|---:|---:|---:|---:|
| None | 1 | 0/97 | 0.046131 | 0.019943 | 0.003483 |
| Stamped mask | 4 | 1/97 | 0.016488 | 0.007027 | 0.001261 |
| Both masks | 4 | 1/97 | 0.016488 | 0.007027 | 0.001261 |
| Both + depth in 1/16 mm steps | 10 | 4/97 | 0.007860 | 0.003350 | 0.000601 |
| Both + depth in 1/64 mm steps | 28 | 4/97 | 0.001920 | 0.000819 | 0.000147 |
| Both + depth in 1/256 mm steps | 97 | 97/97 | 0 | 0 | 0 |
| Exact drying amount | 97 | 97/97 | 0 | 0 | 0 |

The stamped mask changes at indices 32, 64 and 96. The unstamped mask changes only at 32 and 64, so even granting the counterfactual mask adds no distinction. Depth at (1, 0) cm starts at 192/256 mm and always stays positive. Its reading in the finest units is exactly 192 − k. The two coarser readings round down. The [records](return_loss.txt) give class size × frequency, then minimum RMS error, half the maximum distance and the two loss indices for each channel. A zero diameter has no witness.

## Clearing dry sites made the signed estimate worse

| Policy | Film | Roughness | Normal |
|---|---:|---:|---:|
| Carry both starting fields unchanged | 0.084396 | 0.037101 | 0.006605 |
| Clear dry cells and otherwise keep starting values | 0.107158 | 0.047677 | 0.007601 |

At the sensor site, the two starting films were 192 and 64 in units of 1/256 mm. With loss 64, the correct difference is 128. Carrying both levels preserves that difference by cancellation. Clearing only the dry branch leaves a difference of 192. This is one way a correct mask can coexist with a worse action estimate. The table concerns signed effects. Carrying obsolete film would still leave incorrect endpoint values.

When [the two sides dry independently](ZoneResults.md), one depth no longer suffices. Even exact totals and both wet-area maps can leave a local ambiguity.

## Checks and scope

Run `python -B contact/test_class_risk.py` and `python -B contact/test_class_oracle.py`. Compare `python -B contact/return_loss.py` with [the records](return_loss.txt), then run `python -B contact/check_loss.py` and compare `python -B contact/return_figure.py` with [the figure](return.svg).

The [main calculation](return_loss.py) checks every state against scalar events and every analytic material against the scalar wave calculation. It recovers the published replay at k = 64. The [independent check](check_loss.py) uses nested wet-site counts, direct means and scalar fields. The [pairwise calculation](class_risk.py) scales binary target components to integers before taking distances and deciding ties.

Uniform drying and a known starting state make one reading unusually informative. The result does not cover spatially variable loss, optical depth estimation or perception. It establishes no advantage for a trained model.

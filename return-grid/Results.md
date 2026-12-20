# One intermediate survey set the error for the entire history

**The proposed conflict between surveys did not appear.** On each plot, the smallest extra tolerance needed to accommodate all intermediate readings together equalled that needed by the hardest single reading. This held for all three primary cases and all nine sensitivity checks. Every case required some extra tolerance. Choosing one history from the coarse observations alone required more in all twelve cases.

[Protocol published before this calculation](https://github.com/yuanrui3/rain-and-salt-research/blob/b7408c3da1f7d8dfc157ddf949ac61a832f0770d/return-grid/Plan.md) · [Saved predictions](predictions.txt) · [Exact results by pass](scores.txt) · [Interpolation proof](Centre.md)

## A single return versus one shared history

We used five observations per plot, at passes 0, 10, 20, 30 and 40. We found the smallest interval expansion **d** compatible with the chosen shape and froze those expanded intervals. The intermediate surveys received the same initial allowance. No intermediate volumes entered the interpolation. We already knew the [earlier fits](../traffic/README.md), so this is a retrospective comparison.

* **P** lets each intermediate survey choose its own compatible history. It is the largest extra allowance needed by any one survey.
* **J** requires one history to explain all surveys. A positive J − P would indicate that the separate explanations conflicted at that tolerance.
* **E** uses the particular interpolation chosen from the five saved intervals before scoring. Its guaranteed worst error **R** applies to histories satisfying the assumptions. Measurements can fall outside that class.

All values below are litres. Each pair of rows changes only the treatment of decimal precision. Rounding allows half the last printed unit before any extra tolerance. The primary rows use rounding and convexity. Both shapes prohibit increases. Convexity additionally requires average loss per pass to stay level or fall. The last column identifies a binding pair or chord by pass number.

| Plot | Shape | Precision | d | R | P | J | J − P | E | E − J | Binding passes |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| HSM | Convex | Rounded | 15 | 18.45 | 46.5 | 46.5 | 0 | 56.75 | 10.25 | 0,5,10 |
| HSM | Convex | Printed | 15.5 | 18.45 | 51 | 51 | 0 | 61.25 | 10.25 | 0,5,10 |
| HSM | Monotone | Rounded | 11.5 | 24 | 37 | 37 | 0 | 53.5 | 16.5 | 10,15 |
| HSM | Monotone | Printed | 12 | 24 | 37 | 37 | 0 | 58 | 21 | 10,15 |
| LKT | Convex | Rounded | 8 | 16.25 | 27.9 | 27.9 | 0 | 44.15 | 16.25 | 1,30,40 |
| LKT | Convex | Printed | 8.5 | 16.25 | 27.9 | 27.9 | 0 | 44.15 | 16.25 | 1,30,40 |
| LKT | Monotone | Rounded | 0 | 33.5 | 7 | 7 | 0 | 33.5 | 26.5 | 25,30 |
| LKT | Monotone | Printed | 0 | 33 | 8 | 8 | 0 | 34 | 26 | 25,30 |
| UAT | Convex | Rounded | 9.5 | 551/60 | 115/3 | 115/3 | 0 | 2569/60 | 269/60 | 0,25,30 |
| UAT | Convex | Printed | 10 | 551/60 | 115/3 | 115/3 | 0 | 2569/60 | 269/60 | 0,25,30 |
| UAT | Monotone | Rounded | 9.5 | 19 | 30 | 30 | 0 | 37 | 7 | 30,35 |
| UAT | Monotone | Printed | 10 | 19 | 30 | 30 | 0 | 37 | 7 | 30,35 |

For example, the HSM pass-5 reading was printed as 1.34 m³. With rounding and d = 15 L, its lower limit was 1,320 L. At passes 0 and 10 the highest allowed volumes were 1,297.5 and 1,249.5 L. The chord between them limits pass 5 to 1,273.5 L. The resulting 46.5 L shortfall alone explains J. The fixed interpolation gave 1,263.25 L, requiring 56.75 L. The [earlier dense comparison](../traffic/README.md) could adjust the anchor tolerance as well. Its increase in tolerance answers a different question.

## The midpoint problem did appear

![On the UAT plot, separate midpoints imply an increase in the loss rate from 1.617 to 1.992 litres per pass. A feasible reconstruction holds the rate at 1.836.](ranges.svg)

For UAT under both convex fits the midpoint at pass 5 lies 15/14 L above the chord connecting the midpoints at 1 and 15. Each midpoint can occur separately, yet these three cannot occur together. The [single reconstruction](Centre.md) respects the shape while attaining the optimal worst-case bound. The midpoint check passed in the other ten cases.

These questions differ. The midpoint failure concerns a reconstruction rule **before** seeing intermediate measurements. J − P concerns compatibility of the **measurements** at a common tolerance. Equality of the two costs does not validate the underlying damage model.

## Scope and reproduction

Adapted from M. Ferenčík, Z. Dudáková, M. Kardoš, M. Sivák, K. Merganičová and J. Merganič, [Forests 13, 976 (2022), Table 9](https://doi.org/10.3390/f13070976), © 2022 the authors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We converted the [transcribed volumes](../traffic/volumes.csv) to litres and derived conditional intervals, fits and a diagram. HSM lacks a pass-35 reading. Nothing was imputed. Plot areas and reference levels differ. The intermediate passes also ended in a [different travel direction](../pass-direction/Results.md) from the positive anchor passes. The results cannot identify a physical cause, rank machines or estimate measurement uncertainty.

Run from the repository root. Compare each program's standard output with the linked files before proceeding.

```
python -B return-grid/test_centre.py
python -B return-grid/test_score.py
python -B return-grid/predict.py
python -B return-grid/check_grid.py --predictions-only
python -B return-grid/score.py
python -B return-grid/check_grid.py
python -B return-grid/figure.py
```

The [prediction script](predict.py) produced the archived table before the [scorer](score.py) ran. The [checker](check_grid.py) uses supporting lines and tight inequalities for independent certificates. It verifies all 56 query intervals and all 12 joint fits. [Synthetic tests](test_score.py) include a genuine conflict, changed observations, five corrupted records and 162 translation checks. The [figure](figure.py) uses only the saved predictions.

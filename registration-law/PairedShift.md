# What paired shift measurements could establish

For a future calibration with **256 independent draws**, at most 33 possible wins would support a decrease of more than ten percentage points from the independent uniform benchmark. At least 113 definite wins would support an increase of that size. Otherwise report the direction as unresolved. These are decision thresholds for a hypothetical study. We collected no camera data.

A win means that the network beats the fitted table on both normal and roughness response error at both eight and twelve seconds in the [fixed synthetic comparison](Results.md). One draw gives one common reference translation across all four comparisons. A calibration record contains the two bin indices together on the 256 by 256 grid of shifts within ±2.5 mm per axis. Use one sample size chosen in advance, with independent shifts from one common distribution and a verified closed rectangle containing each draw. Adjacent frames or sites in a single image do not automatically supply independent draws. A [grouped control](ShiftClusters.md) shows how counting eight copies as independent can inflate false declarations.

## Count uncertainty against each directional claim

A definite win requires strictly favorable values at all four corners for every bilinear comparison. A possible win is retained unless at least one comparison is non-favorable throughout. Denote the counts by D and U. Even if some probability lands exactly on a bin edge, the true number W satisfies D ≤ W ≤ U. This requires no density limit or assumption about dependence between the axes.

On these fields closing the rectangles changed no classifications relative to the earlier interior calculation. That can fail on another field. If the neural minus table loss is −x on the unit square, it is negative in the interior. All shifts could still lie on the edge x = 0, giving only ties.

## Fixed-size test

Let L and H be the [certified lower and upper endpoints](results.txt) for the independent uniform win probability. Under a change of at most 0.10 in either direction, the true probability lies between L − 0.10 and H + 0.10. The latent count W is binomial under independent draws. For n draws let B(n,p,k) be the probability of at most k successes.

* Use the largest l with B(n,L − 0.10,l) ≤ 1/40. Report a decrease if U ≤ l.
* Use the smallest h with 1 − B(n,H + 0.10,h − 1) ≤ 1/40. Report an increase if D ≥ h.

The lower tail decreases with the success probability and the upper tail increases. Each decision implies the corresponding latent count passed its cutoff. The probability of a false directional declaration under the joint null is at most 0.05 by addition. The guarantee does not cover repeated looks at different sample sizes.

## How much data might help?

We specified two example laws for the indicator pair, with (definite, possible) probabilities (0.10, 0.12) and (0.44, 0.46). Their exact directional powers under independent draws are B(n,3/25,l) and 1 − B(n,11/25,h − 1). The last two columns print those powers rounded to eight decimals. They describe the hypothetical laws only.

```
definite 17936 changed 0
possible 18389 changed 0
32 1 19 0.08972322 0.05825493
64 5 33 0.20485200 0.13736701
128 14 60 0.42048956 0.28487547
256 33 113 0.70951130 0.50602364
512 73 216 0.94673195 0.80792246
```

The first two lines count cells and classification changes. Subsequent rows give n, l, h and the two powers. At 256 draws the increase case has only about 51% power. An unresolved result does not show that independence is a good approximation.

Run `python -B registration-law/test_paired_shift.py`. The [planned checks](PairedShiftPlan.md) rebuild cell values by tent interpolation, verify each cutoff and the adjacent count with exact binomial sums, and exercise ambiguous bins, ties and invalid records. The procedure concerns registration uncertainty on a specified surface. It does not transfer the win rate to other materials or establish visual quality.

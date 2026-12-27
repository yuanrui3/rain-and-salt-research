# A two-unit shift removes all exact class savings

The [five aligned goals](QuietGoals.md) leave only 1,297 distinguishable states out of 4,097. Add two grid units to each of the three interior goals while keeping the endpoints fixed. Now **all 4,097 states can be distinguished** by future midpoint decisions. The shift is 2/4096 of a single code interval. This sensitivity limits the use of a table calibrated to an idealized forcing grid.

A one-unit common shift gives 2,573 classes. Eighteen previous boundaries disappear and 1,294 new ones appear. A larger class count alone does not imply that the new partition refines the old one. Among the 27 independent perturbations, 11 separate every state. None of the alphabets tested fits the ten-bit binary state budget.

Allowing every goal from any of those 27 alphabets at every step gives all 4,097 classes after seven steps. That union permits switching between alphabets. It is a stronger requirement than picking one fixed calibration. Allowing only the aligned goals and their upward one-unit shifts gives 2,617 classes. Allowing every integer goal separates all states within three steps.

## Why three steps suffice with unrestricted integer goals

Let j be the initial boundary between j−1 and j. A target cut k switches on when the update numerator reaches T(k) = 4k − 2 + (k mod 2). For some goal g in [0,4096] to pull k back to j, the interval [T(k) − 3j, T(k) − 3j + 2] must intersect the integer goal range. Equivalently,

    ceil((T(k) − 4096)/3) ≤ j ≤ floor((T(k) + 2)/3).

Clip to 1 through 4096. Neighboring target thresholds differ by three or five numerator units, so their wide inverse intervals overlap. Starting with cut 2048, propagate only the outer limits and retain earlier cuts. The first three updates give the full set by the third. Independent forward bisection finds a separating goal sequence for each adjacent pair and verifies minimal horizons by bounding the reachable outputs before each step.

## All perturbations

Each row gives family, offset or offsets in grid units, classes, stabilization horizon, boundaries lost and gained relative to aligned quarter goals, and minimum fixed index bits. Union 2 uses offsets 0 and 1. Union 3 uses −1, 0 and 1.

```
together -4 4097 9 0 2800 13
together -3 4097 9 0 2800 13
together -2 4097 9 0 2800 13
together -1 2573 9 18 1294 12
together 0 1297 6 0 0 11
together 1 2573 9 18 1294 12
together 2 4097 9 0 2800 13
together 3 4097 9 0 2800 13
together 4 4097 9 0 2800 13
separate -1,-1,-1 2573 9 18 1294 12
separate -1,-1,0 2617 9 0 1320 12
separate -1,-1,1 4097 10 0 2800 13
separate -1,0,-1 2531 8 18 1252 12
separate -1,0,0 2566 10 0 1269 12
separate -1,0,1 4095 13 0 2798 12
separate -1,1,-1 4097 10 0 2800 13
separate -1,1,0 4097 11 0 2800 13
separate -1,1,1 4097 10 0 2800 13
separate 0,-1,-1 2617 8 0 1320 12
separate 0,-1,0 2569 10 0 1272 12
separate 0,-1,1 4097 12 0 2800 13
separate 0,0,-1 2569 9 0 1272 12
separate 0,0,0 1297 6 0 0 11
separate 0,0,1 2566 11 0 1269 12
separate 0,1,-1 4097 12 0 2800 13
separate 0,1,0 2569 9 0 1272 12
separate 0,1,1 2617 8 0 1320 12
separate 1,-1,-1 4097 10 0 2800 13
separate 1,-1,0 4097 13 0 2800 13
separate 1,-1,1 4097 10 0 2800 13
separate 1,0,-1 4097 12 0 2800 13
separate 1,0,0 2569 11 0 1272 12
separate 1,0,1 2531 8 18 1252 12
separate 1,1,-1 4097 11 0 2800 13
separate 1,1,0 2617 9 0 1320 12
separate 1,1,1 2573 9 18 1294 12
union 2 2617 7 0 1320 12
union 3 4097 7 0 2800 13
full all 4097 3 0 2800 13
```

Run `python -B inheritance/test_quiet_alignment.py` to reproduce the [planned checks](QuietAlignmentPlan.md). Exact distinguishability under some continuation does not establish a likely or perceptible change. A [probability calculation](QuietRisk.md) checks a uniform law.

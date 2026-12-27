# Rounding stored rime can bring a frost difference back forever

The [exact two-goal bound](QuietDensity.md) permits at most 41 different readings in the first 17,520 stamps. **Every tested fixed-point grid admits a repeating history with recurring differences.** At 12 fractional bits, one example returns to the same split pair every 15 steps after a prefix of 25. This implies at least 1,167 different readings in that prefix of 17,520, counting stamps 25 through 17,515 at spacing 15. These are constructed possibilities under a chosen rounding rule. A [matched replay](QuietReplay.md) follows the same weather sequence under four representations.

## Change only the stored state

Represent the offset from code 108 by i/S for S = 2ᵖ and i from 0 through S. Start at (0,S). A common goal bit selects g = 0 or S. Update each i to the nearest integer to (3i + g)/4, breaking exact ties toward the even integer. Read out 109 for 2i ≥ S and 108 otherwise. Rounding the update and rounding the output are separate operations.

At p = 2, two low goals move (0,4) to (0,3) and then (0,2). Another low goal leaves (0,2) unchanged because 1.5 rounds to 2. The upper state remains exactly on the output threshold. In exact arithmetic the upper value would keep falling.

## Exhaustive check of reachability

The rows give p, reachable unequal pairs, split pairs, split pairs on cycles and a flag for arbitrarily late splits. A witness gives a prefix and then a nonempty word to repeat. The script returns a witness for every cyclic split pair and prints one per grid.

```
2 8 6 2 1
witness 00 0
3 18 9 1 1
witness 0110 10
4 77 31 2 1
witness 001001 10
6 513 73 2 1
witness 0001101001 0110
8 3594 249 2 1
witness 000001010000011 1111100
10 21632 649 2 1
witness 000011000000011101001 00001001110
12 111142 1471 1 1
witness 0000000010100110010011001 111000100100101
```

Reachable cycles containing splits disprove eventual agreement along every infinite history. Even a cycle without a split could delay a later split indefinitely if it has a path to one. That would rule out a uniform deadline without necessarily producing one history with infinitely many differences. Here the stronger failure occurs on all seven grids.

A first traversal propagated predecessor sets repeatedly and was stopped for cost after five grids. The [replacement](quiet_storage.py) uses the fact that a gap d updates to at most 3d/4 + 1. A gap above four must shrink and smaller gaps cannot grow past four. Only split pairs within four integer units therefore need a return-path search. Equal states always agree thereafter and their absorbing sink is omitted from counts.

Run `python -B inheritance/test_quiet_storage.py`. The [independent check](test_quiet_storage.py) uses rational rounding and strongly connected components over every reachable unequal pair without a gap cutoff. It verifies the cyclic split pairs, checks whether any cycle can reach a split and replays each witness for two periods. The [predeclared cap](QuietStoragePlan.md) was never reached. This result concerns seven fixed-point grids and a deliberately chosen forcing. It gives no estimate for binary64, an engine implementation or typical weather.

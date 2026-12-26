# Shared steps needed to separate update maps

The [protocol](ActionProbePlan.md) compares the shared-only horizon E (all constant maps count as one) with S (all maps distinct after allowing a final action on one branch). The action is outside the shared step count. Triples give minimum, median and maximum over 16 sites.

| Decoder | Bits | S earlier | Equal | S later | E | S | Paired S − E |
|---|---:|---:|---:|---:|---|---|---|
| neural | 8 | 0 | 16 | 0 | 19 / 31.0 / 101 | 19 / 31.0 / 101 | 0 / 0.0 / 0 |
| neural | 12 | 0 | 15 | 1 | 10 / 16.5 / 36 | 10 / 16.5 / 36 | 0 / 0.0 / 4 |
| analytic | 8 | 0 | 16 | 0 | 19 / 34.0 / 83 | 19 / 34.0 / 83 | 0 / 0.0 / 0 |
| analytic | 12 | 0 | 15 | 1 | 11 / 21.0 / 44 | 11 / 21.0 / 87 | 0 / 0.0 / 43 |
| base | 8 | 0 | 16 | 0 | 104 / 104.0 / 104 | 104 / 104.0 / 104 | 0 / 0.0 / 0 |
| base | 12 | 0 | 16 | 0 | 104 / 104.0 / 104 | 104 / 104.0 / 104 | 0 / 0.0 / 0 |

Using E to predict S met the eight-bit neural criterion (16 exact matches out of 16). These worst-case steps have no time units.

| Decoder | Bits | Site | E | S | S − E |
|---|---:|---:|---:|---:|---:|
| neural | 8 | 0 | 29 | 29 | 0 |
| neural | 8 | 1 | 40 | 40 | 0 |
| neural | 8 | 2 | 19 | 19 | 0 |
| neural | 8 | 3 | 55 | 55 | 0 |
| neural | 8 | 4 | 32 | 32 | 0 |
| neural | 8 | 5 | 101 | 101 | 0 |
| neural | 8 | 6 | 45 | 45 | 0 |
| neural | 8 | 7 | 52 | 52 | 0 |
| neural | 8 | 8 | 48 | 48 | 0 |
| neural | 8 | 9 | 29 | 29 | 0 |
| neural | 8 | 10 | 19 | 19 | 0 |
| neural | 8 | 11 | 38 | 38 | 0 |
| neural | 8 | 12 | 28 | 28 | 0 |
| neural | 8 | 13 | 20 | 20 | 0 |
| neural | 8 | 14 | 21 | 21 | 0 |
| neural | 8 | 15 | 30 | 30 | 0 |
| neural | 12 | 0 | 10 | 10 | 0 |
| neural | 12 | 1 | 22 | 22 | 0 |
| neural | 12 | 2 | 16 | 16 | 0 |
| neural | 12 | 3 | 15 | 15 | 0 |
| neural | 12 | 4 | 15 | 15 | 0 |
| neural | 12 | 5 | 20 | 20 | 0 |
| neural | 12 | 6 | 36 | 36 | 0 |
| neural | 12 | 7 | 27 | 31 | 4 |
| neural | 12 | 8 | 31 | 31 | 0 |
| neural | 12 | 9 | 17 | 17 | 0 |
| neural | 12 | 10 | 17 | 17 | 0 |
| neural | 12 | 11 | 15 | 15 | 0 |
| neural | 12 | 12 | 15 | 15 | 0 |
| neural | 12 | 13 | 10 | 10 | 0 |
| neural | 12 | 14 | 11 | 11 | 0 |
| neural | 12 | 15 | 18 | 18 | 0 |
| analytic | 8 | 0 | 37 | 37 | 0 |
| analytic | 8 | 1 | 51 | 51 | 0 |
| analytic | 8 | 2 | 19 | 19 | 0 |
| analytic | 8 | 3 | 35 | 35 | 0 |
| analytic | 8 | 4 | 33 | 33 | 0 |
| analytic | 8 | 5 | 79 | 79 | 0 |
| analytic | 8 | 6 | 83 | 83 | 0 |
| analytic | 8 | 7 | 55 | 55 | 0 |
| analytic | 8 | 8 | 44 | 44 | 0 |
| analytic | 8 | 9 | 24 | 24 | 0 |
| analytic | 8 | 10 | 42 | 42 | 0 |
| analytic | 8 | 11 | 33 | 33 | 0 |
| analytic | 8 | 12 | 32 | 32 | 0 |
| analytic | 8 | 13 | 20 | 20 | 0 |
| analytic | 8 | 14 | 28 | 28 | 0 |
| analytic | 8 | 15 | 30 | 30 | 0 |
| analytic | 12 | 0 | 11 | 11 | 0 |
| analytic | 12 | 1 | 29 | 29 | 0 |
| analytic | 12 | 2 | 13 | 13 | 0 |
| analytic | 12 | 3 | 20 | 20 | 0 |
| analytic | 12 | 4 | 22 | 22 | 0 |
| analytic | 12 | 5 | 31 | 31 | 0 |
| analytic | 12 | 6 | 22 | 22 | 0 |
| analytic | 12 | 7 | 44 | 87 | 43 |
| analytic | 12 | 8 | 42 | 42 | 0 |
| analytic | 12 | 9 | 26 | 26 | 0 |
| analytic | 12 | 10 | 12 | 12 | 0 |
| analytic | 12 | 11 | 18 | 18 | 0 |
| analytic | 12 | 12 | 20 | 20 | 0 |
| analytic | 12 | 13 | 16 | 16 | 0 |
| analytic | 12 | 14 | 14 | 14 | 0 |
| analytic | 12 | 15 | 23 | 23 | 0 |
| base | 8 | 0 | 104 | 104 | 0 |
| base | 8 | 1 | 104 | 104 | 0 |
| base | 8 | 2 | 104 | 104 | 0 |
| base | 8 | 3 | 104 | 104 | 0 |
| base | 8 | 4 | 104 | 104 | 0 |
| base | 8 | 5 | 104 | 104 | 0 |
| base | 8 | 6 | 104 | 104 | 0 |
| base | 8 | 7 | 104 | 104 | 0 |
| base | 8 | 8 | 104 | 104 | 0 |
| base | 8 | 9 | 104 | 104 | 0 |
| base | 8 | 10 | 104 | 104 | 0 |
| base | 8 | 11 | 104 | 104 | 0 |
| base | 8 | 12 | 104 | 104 | 0 |
| base | 8 | 13 | 104 | 104 | 0 |
| base | 8 | 14 | 104 | 104 | 0 |
| base | 8 | 15 | 104 | 104 | 0 |
| base | 12 | 0 | 104 | 104 | 0 |
| base | 12 | 1 | 104 | 104 | 0 |
| base | 12 | 2 | 104 | 104 | 0 |
| base | 12 | 3 | 104 | 104 | 0 |
| base | 12 | 4 | 104 | 104 | 0 |
| base | 12 | 5 | 104 | 104 | 0 |
| base | 12 | 6 | 104 | 104 | 0 |
| base | 12 | 7 | 104 | 104 | 0 |
| base | 12 | 8 | 104 | 104 | 0 |
| base | 12 | 9 | 104 | 104 | 0 |
| base | 12 | 10 | 104 | 104 | 0 |
| base | 12 | 11 | 104 | 104 | 0 |
| base | 12 | 12 | 104 | 104 | 0 |
| base | 12 | 13 | 104 | 104 | 0 |
| base | 12 | 14 | 104 | 104 | 0 |
| base | 12 | 15 | 104 | 104 | 0 |

Run `python contact/action_probe_score.py` from the repository root.

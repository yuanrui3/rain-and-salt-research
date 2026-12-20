# How long ago did the bank dry?

Two ponds can finish empty, reach the same peak and lose no water to overflow, yet leave different marks on their banks. In one constructed pair the bottom half of the bank finishes at 1/2 moisture versus 1/8. A clock for the last wetting of each height explains the difference.

[Design published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/0157701f54bf8d099e478941a0d44e564ca3ae97/spill/ShorePlan.md) · [Full output](shore.txt) · [Independent audit](audit_shore.py)

## What the water totals omit

We enumerated the 90 distinct orderings of two additions of 2, two withdrawals of 2 and two idle ticks. Capacity is 4 and the pond starts empty. A site at or below the water level after a tick resets to 1. Every other site halves its moisture, even on idle ticks. The 16 sites start dry. Their heights range from 1/8 to 31/8 in steps of 1/4.

We paired histories only when the final volume, total overflow, unmet demand and peak level matched. All five groups had multiple histories. There were 14 distinct final moisture profiles overall.

| Final | Overflow | Unmet | Peak | Histories | Profiles | Pairs with different profiles | Fraction |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 0 | 0 | 2 | 15 | 3 | 54 / 105 | 18/35 |
| 0 | 0 | 0 | 4 | 15 | 6 | 84 / 105 | 4/5 |
| 2 | 0 | 2 | 2 | 30 | 1 | 0 / 435 | 0 |
| 2 | 0 | 2 | 4 | 15 | 3 | 54 / 105 | 18/35 |
| 4 | 0 | 4 | 4 | 15 | 1 | 0 / 105 | 0 |
| **All** | | | | **90** | **14** | **192 / 855** | **64/285** |

The 663 ties matter. Whenever the last level equals the peak, every previously wet site is wet again and the other sites have never been wet. Overflow is always zero because even the sum of all additions just fills the pond. This comparison cannot test the effect of positive overflow. The pairs share histories and their frequencies describe this enumeration only.

The largest single-site gap is 3/8. The table gives the first maximizing pair in lexicographic order and the first pair maximizing all four material distances. Each row lists events and the water level after each event. The last two columns report final moisture at the lower eight and upper eight sites.

| Pair | Events | Levels | Lower | Upper |
|---|---|---|---:|---:|
| Site A | −2, 0, 0, 2, 2, −2 | 0, 0, 0, 2, 4, 2 | 1 | 1/2 |
| Site B | −2, 2, 2, −2, 0, 0 | 0, 2, 4, 2, 2, 2 | 1 | 1/8 |
| Material A | 0, 0, 2, 2, −2, −2 | 0, 0, 2, 4, 2, 0 | 1/2 | 1/4 |
| Material B | 2, 2, −2, −2, 0, 0 | 2, 4, 2, 0, 0, 0 | 1/8 | 1/16 |

## A short exact record in this example

A later water level overwrites every earlier wetting at an equal or lower level. Working backward, retain a level and its timestamp only if it reaches some site and strictly exceeds all later levels. When joining two intervals, drop the earlier entries at or below the highest retained level of the second interval. For a site last reached at tick t, moisture at tick T is 2 raised to the power t − T. A site never reached stays dry.

The records matched direct replay exactly in all 2,880 history and split combinations, with at most two entries. Splits carry the true volume and preserve the event clock. The two-entry bound here follows from having only two positive levels. A slowly falling waterline can require many more entries. This test computes the levels during replay and does not establish a speedup.

## Does the omitted history reach a material?

We used the scalar moisture as an artificial frost input to two fixed functions at the same 16 surface coordinates. Phase 0 was used in training. Each distance is the root mean square over sites of a roughness difference or a three-component tangent normal difference in Euclidean length.

| Function | Channel | Above 10⁻¹² out of 855 | Maximum | Half maximum |
|---|---|---:|---:|---:|
| Analytic | Roughness | 192 | 0.131008 | 0.065504 |
| Analytic | Normal | 192 | 0.018867 | 0.009433 |
| Learned | Roughness | 192 | 0.131155 | 0.065577 |
| Learned | Normal | 192 | 0.018728 | 0.009364 |

Any deterministic prediction based solely on the four grouping values is identical for both members of a pair. By the triangle inequality its worst error across the two is at least half their distance. The bound applies separately to each displayed channel and function. It need not be attainable. The functions are being probed for sensitivity, with no comparison of predictive skill, physical wet-soil calibration, rendered image or visibility assessment.

## Reproduce

From the repository root, run `python spill/test_shore.py`, `python spill/report_shore.py` and `python spill/audit_shore.py`. The report checks monotonicity by height, submerged sites, exact split identities and scalar versus vector material calculations to 10⁻¹². A constant material gave zero contrast. Separate controls cover dry and fully submerged banks, equal crests, height ties and partial drying. The audit chooses event positions independently, scans backward for last wettings and reconstructs all grouped counts, distances and maximizing pairs from scalar evaluations.

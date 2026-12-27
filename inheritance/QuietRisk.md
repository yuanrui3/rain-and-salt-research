# A possible difference for every pair can still be rare

Shift the interior quarter goals up two grid units. For **every one of 2,800 adjacent pairs** merged by the [aligned law](QuietAlignment.md), some sequence of nine updates now separates their bytes. Yet when we pick one of these pairs uniformly and draw each goal independently and uniformly, the probability of seeing a difference by step nine is only **0.0873%**. Different pairs can require different sequences.

The probability of ever seeing a difference lies between 0.102435% and 0.102438%, rounding outward. At step 64 alone the probability is about 6.8 × 10⁻¹². Looking only at that step loses almost every earlier disagreement. The largest cumulative probability for a single pair through step 64 is about 4.08%. The average depends on which starts and weather histories are sampled.

## Accounting for unresolved histories

Both states receive the same goal. Since the update is monotone and adjacent states remain adjacent or merge, the upper state alone identifies an unmerged pair. For each pair and remaining length, sum counts over its five successors. For cumulative disagreement, a split already seen contributes all remaining words. For disagreement at a specified time, keep updating after a split. A pair that merges can never split again. Thus an upper bound on eventual disagreement adds the probability of all still unequal pairs that have yet to split to the cumulative probability.

The control has no splits. Its loose upper bound at early steps reflects surviving pairs even though none can ever disagree under that law. With a one-unit shift only 1,294 pairs can split. All counts refer to the original aligned population.

## Reproduction

Columns give common interior offset, horizon, pairs admitting a split by then, cumulative probability, current probability, unresolved mass, upper bound on eventual probability, and largest cumulative probability for one pair. Probabilities are rounded for display.

```
0 1 0 0 0 0.634285714 0.634285714 0
0 3 0 0 0 0.154285714 0.154285714 0
0 9 0 0 0 0 0 0
0 18 0 0 0 0 0 0
0 64 0 0 0 0 0 0
1 1 0 0 0 0.680571429 0.680571429 0
1 3 30 0.000125714286 8.28571429e-05 0.30518 0.305305714 0.04
1 9 1294 0.000541501806 3.24238629e-05 0.0473738988 0.0479154006 0.04011776
1 18 1294 0.000632237502 2.46053697e-06 0.00355591741 0.00418815491 0.0402094404
1 64 1294 0.000639616679 4.40461603e-12 6.35668531e-09 0.000639623036 0.0402170904
2 1 0 0 0 0.726857143 0.726857143 0
2 3 59 0.000237142857 0.000151428571 0.405482857 0.40572 0.04
2 9 2800 0.000872832914 5.02787657e-05 0.0731357189 0.0740085519 0.040610304
2 18 2800 0.00101296652 3.7995865e-06 0.00548971518 0.0065026817 0.0407827437
2 64 2800 0.00102435968 6.80084634e-12 9.81261625e-09 0.00102436949 0.040796778
```

Run `python -B inheritance/test_quiet_risk.py` for the [planned checks](QuietRiskPlan.md). A forward flow keeps track of previously split pairs, a separate partition checks reachability and explicit replay verifies each pair at one and three steps. These are synthetic probabilities of disagreement between raw trajectories. They do not estimate a particular decoder's errors or the frequency of visible artifacts.

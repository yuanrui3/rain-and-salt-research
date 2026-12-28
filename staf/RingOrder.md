# The fifth lamp helped distinguish weather order

On the same synthetic surfaces, the vertical lamp [did not increase the threshold for distinguishing the two material sources](RingSites.md) within a schedule and history. It did increase the threshold for distinguishing **AB from BA**, even when the two hypotheses could use different schedules and material sources.

We compared all 12 panels formed by two histories, three schedules and two material sources. Each panel contains the same 16 UVs at a single instant. Each hypothesis may adjust one positive gain shared by every site and lamp. Entries are the smallest relative error allowances on both panels that would permit an exact match, expressed as percentages.

| Comparison | Pairs | Four lamps | Five lamps |
|---|---:|---:|---:|
| Different histories, same schedule and source | 6 | 1.11217% | 1.18649% |
| Different histories, source free | 12 | 1.10623% | 1.17262% |
| Different histories, schedule free | 18 | 1.02042% | 1.08959% |
| Different histories, both free | 36 | 1.01306% | 1.07335% |
| Same history, largest threshold | 30 | 0.46899% | 0.51502% |

The first four rows take minima over nested or overlapping sets. The last takes a maximum. With both choices free, the closest cross-history pair was continuous reference AB and one-step neural BA for both lamp sets. The largest within-history threshold came from one-step neural BA and continuous reference BA. The gap between these extremes was 0.54406 percentage points with four lights and 0.55833 with five.

Consequently a 1% allowance permits each pair within a history to match but no cross-history pair. Pairwise overlap does not imply a single reading common to every panel. These checks concern a finite set of previously inspected synthetic signals. They do not test a classifier or measure the accuracy of a signed weather contrast.

[Plan](RingOrderPlan.md) · [Calculation](ring_order.py) · [All extrema](ring-order.txt). Labels give history, schedule (1, 4 or C for continuous) and source (r for reference or n for neural). The computation checks 66 unordered pairs per lamp count by direct gain interval intersection and a separate log-ratio calculation.

[One reading for all six panels](RingJoint.md) tests simultaneous overlap within each history.

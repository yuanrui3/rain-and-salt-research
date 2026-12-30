# When every pair of conditions agrees but the trip decision changes

A photograph requires a subject, adequate light and a clear line of sight at the same time. Suppose all other requirements, including returning before sunset, are guaranteed. A successful excursion pays +1, an unsuccessful one −1 and staying home zero. Consider two invented ensembles of seven equally likely scenarios. A one denotes a satisfied requirement.

| Conditions | Ensemble A | Ensemble B |
|---|---:|---:|
| 000 | 1 | 0 |
| 001, 010, 100 | 0 each | 1 each |
| 011, 101, 110 | 1 each | 0 each |
| 111 | 3 | 4 |

Each requirement holds five times. Each pair holds four times. In fact every two-variable table agrees cell for cell. Yet A gives the trip expected utility −1/7 and B gives +1/7. Multiplying individual probabilities gives 125/343. Assuming light and visibility are independent conditional on subject presence gives 16/35. Both approximations stay home in both ensembles. A planner that has the full forecast can count simultaneous successes before averaging.

## How strong can the reversal be?

With n ≥ 2 binary requirements, fix every distribution obtained by dropping one requirement. Let the smaller success probability be a and the larger a+d. For opposite decisions with absolute expected utilities at least t > 0 we need

    a ≤ (1−t)/2,    a+d ≥ (1+t)/2,    d ≥ t.

The differences in mass cancel along every edge of the binary cube, because summing over the varying coordinate gives the same marginal. Starting with d at all ones therefore forces alternating signs and magnitude d everywhere. Each ensemble needs at least d in half the cells, in addition to the shared mass a at all ones. Writing m = 2^(n−1), this implies

    1 ≥ a + m d ≥ (1+t)/2 + (m−1)t.

Thus **t ≤ 1/(2^n−1)**. To attain equality put t in each of the m alternating cells for each ensemble, using opposite sets of cells. Add (m−1)t at all ones in both. This argument requires agreement of every (n−1)-variable table. For n greater than three, pairwise agreement alone is a weaker condition.

## Equal-weight ensembles

For s equally weighted scenarios, the absolute utility in units of 1/s is an integer with the parity of s. The largest strict reversal margin in those units is the largest positive integer r of that parity with (2^n−1)r ≤ s, or zero if none exists. Repeat the construction r times in counts, then put half of the remaining scenarios at all ones and half at all zeros in both ensembles. The extra scenarios contribute zero net utility.

The [check](test_joint_gates.py) groups all count tables by their projected tables and compares the extreme success counts in each group. The integer formula followed inspection of sizes 1–9 for two requirements and 1–12 for three. Additional checks cover three requirements at sizes 13–15 and four at sizes 1–5. With three requirements, seven scenarios suffice for a strict reversal, eight do not, and fourteen is the first even size that works.

A strict reversal differs from a change in the selected action. Add a shared success to both seven-member ensembles. A now has four successes in eight and stays home on the tie. B has five in eight and goes.

## When pairwise summaries suffice

One known impossible combination eliminates the ambiguity. The difference at that cell must be zero, so the alternating difference vanishes everywhere. More generally, if a particular cell has probability at most b under both laws, then d ≤ b and so t ≤ b. For the all-failure cell and n = 3 the bound min(b, 1/7) is sharp. Scale the seven-member construction by 7t and divide the remaining probability equally between 001 and 111 in both laws. This leaves the all-failure mass at most t and the two expected utilities at −t and +t.

An impossible combination is a constraint on the forecast, not just a missing reading. A clear view of a fixed patch can be defined even with no subject present. If instead the recorded flag requires a visible subject, some combinations are impossible by definition. Decide what each flag means before applying this example.

This is a limit on summaries of a forecast. It does not establish the frequency of these scenarios, forecast accuracy or an advantage for any learned transition.

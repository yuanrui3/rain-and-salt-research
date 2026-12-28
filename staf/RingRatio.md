# How precisely must two explanations agree about gain?

At a maximum gain ratio of 1.005, the [one-step brightness test](RingMargin.md) certified **no whole instance**. Checking actual rounded readings instead distinguished the two weather orders on **six of 16**. At 1.01 every instance had at least one ambiguous pair, even with the vertical lamp.

| Largest admissible gain ratio | Matching pairs, four lamps | Matching pairs, five lamps | Instances with no match, either design |
|---:|---:|---:|---:|
| 1 | 5 | 5 | 14 |
| 1.005 | 100 | 100 | 6 |
| 1.01 | 196 | 196 | 0 |
| 1.02 | 460 | 395 | 0 |
| 21/19 | 566 | 395 | 0 |

The 576 comparisons per design come from 36 opposing candidate pairs within each of 16 synthetic training instances. A match means that both candidates can produce exactly the same eight-bit linear readings at every site and lamp. Each gain lies between 0.95 and 1.05. Each reading can independently vary by 1% before rounding. The ratio compares the larger allowed gain with the smaller one across explanations. A ratio of 1.01 is different from allowing each gain to deviate by 1% from a nominal value. The last row imposes only the original gain interval.

At 1.005 the six fully separated instances were 0, 4, 6, 11, 12 and 13. At 1.02 the extra lamp removed 65 ambiguous pairs, yet every instance retained some ambiguity. The [full counts](ring-ratio.txt) also show how many pairs the exact check ruled out after the sufficient certificate left them unresolved.

## A decision without sampling gain

The [rounding method](RingCodes.md) raises gain lower bounds until both explanations can produce a common code at every coordinate. Here each step also raises the smaller gain to at least the larger gain divided by the ratio limit. That adjustment preserves every feasible gain pair. At convergence we verify the pre-rounding values and codes directly. If neither gain exceeds its limit, the next iteration either finishes or at least one minimum target code increases. Enforcing the ratio twice without changing code constraints cannot move the gains again.

A separate descending calculation starts from the highest gains. It reduces each upper bound to keep its lowest possible readings below the first excluded code edge. A strict upper bound on one gain also implies a strict upper bound on the other after multiplication by the ratio limit. Both passes use exact rational comparisons on binary64 inputs. The descending pass alone is used only as a cross-check.

The [implementation](ring_ratio.py) compares both passes with exhaustive code enumeration on 750 small cases. An additional post-collection check forces one gain to reach at least 1.01 and the other to remain strictly below one. A ratio cap of 1.01 fails. Increasing it by 10⁻²⁰ succeeds. Closing the excluded edge incorrectly admits equality.

The [plan](RingRatioPlan.md) follows inspection of the sufficient bound. These are feasibility counts under a specified synthetic error model. They give neither error rates nor requirements for real camera metadata.

[Exact ambiguity boundaries](RingCut.md) distinguish how many pairs can match from when the first match becomes possible.

# Can a survey tell when the deepest contact mark faded?

A field protocol can measure the same positions repeatedly and still report only an average. [Helexa et al., §§2.1 and 2.5](https://doi.org/10.3390/f17101133) measured rut depth at three fixed positions along a wheel track and averaged them after each pass. The positions are subsamples of one run. The raw observations are available by request. [A separate truck study](https://doi.org/10.1016/j.jterra.2024.101017) monitored recovery for up to two years. Neither a count of wheel passes nor a long follow-up by itself tells us when a particular point recovered after release.

This is an invented identification check motivated by those measurement designs. We use no field values or requested data. Keep the [contact witness and storage tests](../contact/Witness.md) separate. Here contact, release, a matched unaffected reference and an exact instrument are given. There is no further loading or rebound. We isolate what gets lost if site identities are removed.

## Fixed calculation

Consider three registered sites A, B and C. Their responses just after release, relative to the matched reference, are (3, 2, 1) in arbitrary units. At each of four subsequent ticks each site may stay at its current integer level or drop by one, never below zero. Count each distinct labelled trajectory once, including every permitted history at the two other sites. Remaining at zero is one transition. The initial labels are known in every condition.

A response is resolved above one. For A, the initially deepest point, record the first tick with response at most one, or a distinct right-censored code if still resolved at tick 4. This is a discrete threshold crossing with no latent rebound. It is a different estimand from declaring sustained loss under irregular monitoring. Also classify whether A remains resolved at tick 3.

Compare the following records for ticks 1 through 4.

1. All three labelled readings.
2. All three readings sorted separately at every tick.
3. The same sorted readings plus the identity of A at tick 2, meaning its measured value there even in a tie.
4. Only the sum at each tick, equivalent to exact means.
5. Sorted readings at ticks 2 and 4 only.

For each record return the entire feasible set of crossing codes. Report the number of distinct records, records admitting more than one code, labelled histories in those ambiguous records, histories whose status at tick 3 is ambiguous, and maximum number of possible codes. These are finite counts under the specified enumeration, with no probability interpretation. Show the lexicographically first ambiguous full sorted record if any, with two complete witnesses for the earliest and latest feasible codes. Use numerical ascending order within each row, chronological order across rows, and treat censoring as later than tick 4.

The primary question is whether retaining every individual value without its site identity ever leaves the crossing of A unresolved. Does one mid-course observation always suffice to fix that? A negative or a positive result concerns only this fixture. Do not adapt the threshold, site count or visit times after scoring.

## Independent checks

For the full sorted records, consider the bipartite graph between consecutive visits. Keep edges that can belong to a perfect matching. [Tassa](https://arxiv.org/abs/1107.4711) treats the general allowed-edge problem. Three sites permit direct enumeration of permutations. Treat repeated values as distinct slots. Propagate A from its unique initial slot through these edges and optionally constrain its value at tick 2. A complete slot path can be realized by choosing a supporting matching independently at each step, then composing. The other sites have no additional constraints across visits. A feasible individual edge without a supporting perfect matching is insufficient.

Check every code set against a second calculation over possible labelled current states and past crossing codes, without retaining complete paths. Require agreement with the matching check wherever applicable. Verify that revealing more observations never enlarges any feasible set, fully labelled records always decide both outcomes, B and C can be renamed together with their initial levels, and a positive scaling of all levels, step sizes and threshold leaves decisions unchanged. Verify witnesses by direct playback. Reject malformed or impossible records. Stop interpretation on discrepancy. Publish the design before enumerating the outcomes.

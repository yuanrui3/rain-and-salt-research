# An exact reset when both codes agree

Consider two candidate histories, with additive integer errors of magnitude at most one and independent limits of one or two on the change of each error. We test the existence of a common reading path. At a stamp where both codes agree, replace the reading with that code. Both errors become zero. Every neighboring error already lies within one of zero. Thus this replacement preserves feasibility, even at several stamps at once.

At a gap of two codes only the middle reading works. At a gap of one there are two choices, the candidate codes themselves. A larger gap precludes any shared reading. Consequently we need at most two ordered choices per stamp, including the segment boundaries. This restriction can lose attainable endpoint values while preserving the answer to every compatible feasibility query.

## Joining the decisions

Store one bit for each pair of allowed first and last choices, ordered from low to high at each end. An unused row or column is zero. Set the bit if a restricted reading path connects that pair. For a join, a pair is reachable exactly when some shared choice connects it through both segments. This is Boolean multiplication of two 2 × 2 matrices. A singleton segment uses the diagonal on its available choices.

When both endpoints have two options, two crossing paths force both uncrossed pairs as well. The [endpoint relation](GapChunk.md) permits all differences within one interval and both uncrossed differences lie between the crossing differences. Fixing common-code stamps to their exact readings adds only point constraints. Thus among the 16 possible masks we exclude exactly the three that contain both off-diagonal entries but lack one or both diagonal entries.

At two boundaries of gap +1 all 13 remaining patterns occur in the [finite closure](GapInterface.md). Either endpoint choice can be forced from outside. For instance, at codes (0,1), prepend codes (2,0), forcing reading one there. A limit of one on the first error and two on the second forces reading zero at (0,1). Swapping limits forces reading one. Reversing these edges supplies suffixes. Applying these restrictions independently on both sides distinguishes any two different masks. Three bits therefore cannot encode the decision exactly for this fixed interface and arbitrary contexts.

## Independent check and limit

We rebuilt the closure using absolute codes from 0 through 2, keeping both unrestricted and restricted Boolean matrices. The 81 ordered boundary pairs gave 56,203 compatible joins. The restricted matrices gave exactly the partitions from the earlier context calculation. We checked both one-edge forcing directions for every two-choice boundary. See the [plan](GapResetPlan.md), [absolute-code check](gap_reset.py) and [mask list](gap-reset.txt).

A zero limit breaks the argument. From (0,2) to (0,0), limits (0,2) permit readings (1,1). Resetting the second reading to zero violates the first limit. The proof also requires the candidate pairing and ordering to remain consistent across a join. The four bits encode feasibility only. Once the caller guarantees [compatible overlaps](GapMask.md), joins need no separate boundary labels. They do not encode physical state or sensor likelihood.

# Can filling a dry gap reverse a trip choice?

Before a numerical comparison, freeze this bridge to the three-hour case of [fixed total correction](NormalizedPulse.md). Set b in [−2,2], initial soil excess 43, no prior runoff, retention 50/51, capacity 59.4, intake limit 10 and total 16 at both sites. Repeat the analytical check with retention exp(−1/48). Use the same three member weights (3/8,3/8,1/4) at each site. Each cell lists raw rain before clipping and restoring total.

| Site | Member 1 | Member 2 | Member 3 | Return |
| --- | --- | --- | --- | --- |
| A | (−b,16,b) | (−b,16,b) | (0,16,0) | 589 |
| B | (8,8,0) | (0,16,0) | (8,8,0) | 590 |

Sunset 600. Compare true windows with their closed hulls, leaving empty sets empty. At zero, expect B instead of hull choice A. At radius zero expect true worst regret 1/4 for B, hull prediction zero for A but true loss of A at zero 5/4. At total variation radius η the contrast of A against B at either end uses atom differences (0,2,−2). Check gain 1/4+4η through η=1/4 and then 5/4+2(η−1/4) through 5/8, saturating at 2. Verify against the home alternative and the direct water equations. Preserve a failure if any expected value is wrong. No empirical outcomes.

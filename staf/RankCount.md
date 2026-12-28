# Counting the successful records a second way

An independent enumeration recovered all **24** seven-byte choices for the five common reading times. Only **18** survive when the two histories can have different observation times. Four positions occur in every minimum design under either rule, numbered 3, 4, 41 and 53 with index 4 × site + lamp.

The [first six-byte design](RingPixels.md) can be extended by position 54, 60 or 62 when the reading times agree. Allowing different times eliminates position 62. The remaining choices are site 13 under lamp 2 and site 15 under lamp 0. Both site and lamp indices start at zero.

The [six disjoint constraints](ring-pixels-complete.txt) must each contribute a position. The [check](rank_count.py) reconstructs these constraints from the central observations, then tries all 23,328 choices of one position per constraint. It appends every possible seventh position and removes duplicates and repeated positions. This leaves 1,003,104 distinct seven-position sets, including every possible solution of that size. It tests these sets against the observed conflicts without relying on the earlier search recursion.

The [plan](RankCountPlan.md) was written after seeing the earlier optimum counts. The [result](rank-count.txt) checks the enumeration and uses the same synthetic panels. It supplies no new validation surfaces.

[Sequential exposures](RankSweep.md) allow each lamp to observe the surface at a different time.

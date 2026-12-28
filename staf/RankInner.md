# Why the lower bound transfers to continuous time

Seven readings suffice for the [continuous response model](RankContinuum.md). Showing that fewer cannot suffice takes a second argument. It would be incorrect to rule out six bytes solely because two outer bounds overlap. An interval enclosure can include codes no input produces.

We instead checked whether the five original observation times reproduce their finite code sets in the continuous model. We evaluated all 64 registered coordinates for 192 candidates at all five times. Both ends of each permitted brightness interval were enclosed before rounding. **All 122,880 endpoint decisions** were unambiguous and matched the original finite codes. With continuous independent errors every integer between the two rounded endpoints is attainable.

Consequently, each collision that ruled out a selection on the finite grid is a collision at allowed times in the continuous model. The [finite lower bound](RankRepair.md) requires at least seven registered raw bytes even when the readings within a panel share a time. Making the set of allowed times larger cannot restore any failed selection. The upper bound permits separate times for each coordinate, so the same minimum applies to both timing rules.

The [verification](rank_inner.py) also computes 4,032 unrounded responses using separate 65-digit decimal formulas for the seven selected positions at 15, 120 and 225 seconds. All fell inside the directed bounds. That diagnostic checks the implementation, while the directed bounds establish the rounding decisions. See the [plan](RankInnerPlan.md) and [report](rank-inner.txt).

This minimum applies to one fixed subset of the 64 raw coordinates for a binary decision on the inspected candidates. It does not constrain encoders allowed to compute the decision before saving.

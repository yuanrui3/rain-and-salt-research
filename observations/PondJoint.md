# One assignment that reverses every single-sweep comparison

Starting from the more humid half on long sweeps, shorten the measurements of pairs 11, 37, 73 and 155. Lengthen those of pairs 33, 42, 119 and 135. Indices start at zero in the selected training pairs, before sorting by humidity. The total remains 82 long sweeps.

This assignment realizes all four positive differences in the [four-exchange column](PondSwap.md). That matters because separately maximizing each difference need not give a single example. We recomputed the four scores directly from the assigned lamp arrays and checked their agreement with the predicted changes.

The [second witness](pond-joint.txt) uses 21 exchanges within 57 ranks on either side of the split. It establishes feasibility at the smallest eligible radius. We did not minimize the number of exchanges inside that radius.

Each witness lists indices to shorten and lengthen, then differences in order FF versus FR, FF versus RF, RR versus FR and RR versus RF. Objective zero means we optimized only the first difference and checked the rest afterward. The [plan](PondJointPlan.md) and [code](pond_joint.py) require a positive difference above 10⁻¹⁸ in mean squared error. No assignment in the same class produces a reversal with unrounded frost.

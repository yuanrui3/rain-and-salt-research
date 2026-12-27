# Shared rounding can increase apparent drift

In the [ring measurements](PanelPhase.md) sharing the thresholds helped on average. A single ideal lamp shows why this can reverse. In byte units compare ordered intensities A=(100.25,100) to B=(100.5,100.25). Both differences are 0.25. Each intensity x can be realized by an upward unit normal with vertical component x/255 under an overhead lamp.

Under a shared uniform threshold, A rounds to a difference of one on the first quarter of the threshold interval, B on the second quarter. Elsewhere both differences vanish. Hence the expected squared difference is 1/2 byte squared. Independent thresholds give 2 × (1/4) × (3/4) = 3/8. Comparing A to itself gives zero with a shared threshold and 3/8 with independent thresholds.

For equal gaps g lying within one byte interval, let h be the overlap length of the two gaps. The shared cost is 2(g−h), the separate cost 2g(1−g). Sharing helps precisely when h>g². In the [planned](ThresholdSignPlan.md) [exact sweep](threshold_sign.py), the shared cost was lower in 581 ordered cases, equal in 34 and higher in 880. The [difference](threshold-sign.txt) ranged from −1/2 to 1/2 byte squared. The counts depend on the chosen grid. They do not estimate frequencies for measured scenes or change the results for the three-lamp reconstruction.

# Why the first saved interval fails

This is a retrospective check of the [first reported violations](Results.md). Hold the air at −3 °C and look at the site after 3,820 seconds. The table shows the canonical material inputs (coverage, frost) immediately to either side of the three implicated grid cells. Each initial heat is its listed numerator divided by 4,294,967,295. Both runs begin with the same initial heat. The second run adds 1/15 before cooling.

| Heat numerator | No pulse | Pulse |
| ---: | ---: | ---: |
| 18,627 | (137, 14) | (117, 11) |
| 18,628 | (137, 14) | (117, 10) |
| 364,122 | (137, 14) | (117, 10) |
| 364,123 | (136, 14) | (117, 10) |
| 1,044,718 | (136, 14) | (117, 10) |
| 1,044,719 | (136, 14) | (116, 10) |

First, frost changes only in the pulsed run. Next, coverage changes only in the unmodified run. Finally, coverage changes in the pulsed run. The paired condition has already failed by the second change. The pulsed run alone violates the separate condition at the third. One saved interval contains all these changes.

The [check](test_first_choice.py) evaluates both grid endpoints of each cell with the original 90-digit scalar calculation and the vectorized replay, independently of the partition sweep. These six samples confirm the displayed changes. The full sweep establishes their ordering within the first record. A difference in a material input need not be visible on the rendered surface.

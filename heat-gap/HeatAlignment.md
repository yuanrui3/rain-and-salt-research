# Two identical thickness checks can miss a change in stored heat

Start two synthetic cells with different heat. Cool them together, then warm them together. Compare two ways to process the cooling event. Both predict the same thickness difference at **both event boundaries**. They disagree about the heat still stored at each boundary.

| Implicit cooling schedule | Heat pair after cooling | Thickness contrast | Heat pair after warming | Thickness contrast |
|---|---|---:|---|---:|
| Two equal steps | (−1, 0) | 1 | (0, 2/3) | 0 |
| One combined step | (−1, 1/3) | 1 | (0, 8/9) | 0 |

Values are in units of S defined below. The warmer state is ice free in both calculations at both visits. Measuring only ice thickness discards its positive heat.

## Derivation

The [constructed weather](HeatAlignmentPlan.md) has cooling rate −86/85 and warming rate 172/85 in mm of ice equivalent per hour. The damping b is 11.57 × 3.6 / (4186 × 0.025) per hour. Set T = 1/b hours and S = (86/85)/b mm of ice equivalent. We compare dimensionless heat x = H/S at elapsed times in units of T.

The starts are 1 and 3. The implicit cooling update of length u first subtracts u, then divides any positive remainder by 1+u. Two unit steps pass through (0,1), giving (−1,0). One step of length two gives (−1,1/3). In the half-unit warming step add one and divide any positive result by 1.5. The remaining gaps differ by 2/9 after warming.

For continuous cooling a positive start x reaches zero at log(1+x) and then cools linearly. Both branches have frozen by time two, with heat gap log 2. This continuous solution agrees under subdivision. The discrete calculations agree with one another on the two thickness checks but both differ from continuous replay.

The [test](heat_alignment.py) calls the [published cell](../transition/cell.py) and checks individual endpoints, separate and batched inputs, an equal-start control and explicit composition. See the [numerical report](heat-alignment.txt). The [next cooling event](HeatReturn.md) shows when the error becomes measurable in thickness. This constructed check concerns a numerical model only.

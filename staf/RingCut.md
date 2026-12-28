# When does the first weather pair become ambiguous?

The vertical lamp eliminated 171 of the 566 four-lamp pairs that could match when the gains were free within their bounds. **It did not delay the first possible ambiguity on any of the 16 training instances.** The two questions give different answers because removing many matches can leave the most confusable pair untouched.

A candidate pair compares opposite weather orders on the same synthetic surface, with material source and update schedule free to differ. As in the [fixed ratio tests](RingRatio.md), every linear reading has up to 1% error before eight-bit rounding. Each panel has one gain in [0.95,1.05]. We seek the smallest possible ratio of larger to smaller gain among matching panels, allowing a limiting value that may never be attained.

| Pair status | Four lamps | Five lamps |
|---|---:|---:|
| Can match at equal gain | 5 | 5 |
| Can match only above an open boundary | 561 | 390 |
| Cannot match at any allowed gains | 10 | 181 |

For either design, the first ambiguity on instances 8 and 9 already occurs at equal gain. Instance 6 tolerates the largest ratio before the first ambiguity. Its exact boundary is 36478338548151756366/36192551348692447865, about 1.0078963. The pair still separates at equality. Every larger allowed ratio admits a match. The [full table](ring-cut.txt) uses > for an open boundary and >= for an attained one. Pair indices give AB then BA in [panel order](RingMargin.md).

## Why the boundary can be open

Suppose two different gains give a common code vector. Increase the smaller gain by a sufficiently small amount. For every coordinate the smallest and largest reachable codes stay fixed immediately to the right, including at a half-step. There are finitely many coordinates and the smaller gain has room to increase. Thus the same observation is possible with a strictly smaller ratio. Only equal gains can attain the infimum.

Even an infimum of one need not mean equal gains work. In a one-bit example, choose the two panels so a match requires the first gain to be at least one and the second to be strictly less than one. This is possible with two coordinates. Use (0.5/1.01, 0.25) against (0.75, 0.5/0.99). The first code must be one and the second zero. Both gains can approach one without meeting.

## Computing a boundary without a tolerance

Partition the first gain at every change of any minimum or maximum code. Process simultaneous changes together. Each interval includes its left endpoint and excludes its right. Test the largest allowed gain separately. Within such an interval, let l and u be the lowest and highest codes possible at one coordinate. For second-panel brightness y and gain h, overlap at that coordinate requires

    (l − 1/2)/(255 × 1.01y) ≤ h < (u + 1/2)/(255 × 0.99y).

Intersect these intervals over coordinates and with the closed gain bounds. Each surviving rectangle in gain space admits a common code vector. If its two intervals intersect, ratio one works. Otherwise divide the larger interval's lower endpoint by the smaller interval's supremum. Minimize across rectangles, preferring an attained tie.

The [implementation](ring_cut.py) checks 864 small constructed cases in both directions against output enumeration. On the training panels the independent ascending and descending searches agreed with all five earlier ratio decisions. They also agreed at each finite cut and just above it by 10⁻²⁰, capped at the maximum allowed ratio. The [plan](RingCutPlan.md) concerns inspected synthetic inputs. It gives no guarantee about another surface or a real instrument.

[An explicit decoder](RingDecode.md) can fail even when opposite histories have disjoint observation sets.

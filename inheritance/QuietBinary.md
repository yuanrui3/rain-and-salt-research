# When two weather settings give the same test as an entire interval

In the [saturated frost cell](QuietRange.md), suppose each half-hour goal must be either a or b. Both histories receive the same choice. Allowing every intermediate goal makes it easier to find a difference between their rounded codes. But if the starting gap is at least **one third of the goal span**, the two tests give exactly the same possible disagreement times. This statement concerns individual stamps. A single endpoint sequence need not reproduce all the disagreements of a continuous sequence. In one [two-stamp test](QuietRun.md) every stamp permits a split, yet late splits cannot persist through the next step.

## Why one third?

Let q = 3/4, B = b − a and x < y. At step n a common goal sequence contributes a shift s to both states. They differ in code if a half-integer lies in

    (qⁿx + s, qⁿy + s].

The endpoint choices produce a finite set of shifts whose smallest and largest members match the extremes of the continuous model. For n ≥ 1 the maximum spacing between neighboring shifts is

    Dₙ = (1 − q)B q^(n−1).

For B = 0 both models coincide. Otherwise at step one there are just two shifts with spacing D₁. Each next set consists of two copies of the old set scaled by q and translated by (1 − q)a or (1 − q)b. Inside either copy the maximum spacing is qDₙ. Where their spans overlap, adding points can only reduce the gaps. If disjoint, the gap between copies is

    (1 − q)B − q(1 − qⁿ)B ≤ qDₙ,

since the difference between the left and right sides is (1 − 2q)(1 − qⁿ)B. Equality of the maximum spacing with the claimed bound follows at the lower edge. The smallest possible positive increment above the minimum comes from choosing b just once, at the earliest step.

Thus the intervals for consecutive shifts join without gaps whenever qⁿ(y − x) ≥ Dₙ. Touching suffices because the right end is included. Cancelling powers gives 3(y − x) ≥ B. Their union then covers exactly the same cuts as the continuous model. Equal starts always agree, separately.

For sharpness choose goals 108 and 109 and starts centered on 108.5 with positive separation d < 1/3. The middle goal preserves a split at step one. Either endpoint moves the midpoint by 1/8, more than the remaining half-gap 3d/8. Both states land on one side. At equality the lower goal places the upper state exactly on the cut, restoring a split. This example tests the universal bound and starts with different codes.

## Exhaustive small check

The [planned audit](QuietBinaryPlan.md) used the same grid and steps 1 through 8. Columns give cases, stamps with a false alarm from the continuous model, stamps with a missed difference and cases with any false alarm. The wide and initially agreeing subsets overlap.

```
all 2025 83 0 75
wide 1560 0 0 0
agree 945 64 0 57
```

Run `python -B inheritance/test_quiet_binary.py`. An [integer enumeration](test_quiet_binary.py) of every goal word checks a [rational union of intervals](quiet_binary.py) and the maximum spacing. The first oracle draft incorrectly scaled the goal term by four. Correcting the conversion from quarter units restored agreement without changing the interval calculation or grid. These counts describe the constructed inputs. The proof assumes exact updates and free switching between two goals.

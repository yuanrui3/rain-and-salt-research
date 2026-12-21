# A third history can make two readings indistinguishable

Two nights suffice. Suppose each weather order yields two readings because we compute it twice, using a fine and a coarse integration step. We want the **same code** for both computations of a given history, but **different codes** for the two histories on each night. Codes are shared across nights and nondecreasing in the reading.

| Night | History | Fine | Coarse |
|---|---|---:|---:|
| A | Rain first | 0 | 1/4 |
| A | Cold first | 1/2 | 3/4 |
| B | Rain first | 1/4 | 1/2 |
| B | Cold first | 1 | 1 |

Night A alone is easy. Place a cut at 1/2 and use the upper code at equality. Night B alone is also easy. Place a cut at 1. Together, A's rain history must share its code with B's rain history at 1/4. B's rain history must share its code with A's cold history at 1/2. This forces both A histories into the same code regardless of bit depth. A cut at 1 still separates B.

This example has exact ties. To see why monotonicity matters, change only B's rain readings to **1/8 and 5/8**. None of the four readings from A occurs in B. If the codes are nondecreasing, equal codes at 0 and 1/4 force 1/8 to have that code too. Equal codes at 1/2 and 3/4 fix the code at 5/8. The same obstruction remains. An arbitrary nonmonotone encoder, however, could assign zero to all four rain readings and one to all three distinct cold readings. Memorizing this finite list supplies no forecast on new inputs.

## Why the minimum can be certified

For each history draw the closed interval between its readings. A nondecreasing code with the same value at the ends is constant throughout. Overlapping intervals must carry the same value. Following a chain gives constancy on a whole connected component. Conversely, numbering the components from left to right gives a stable code, so the chains account for every forced collision. In a finite collection, different components have a positive gap.

Now consider only nights with histories in distinct components. If their components are numbered i and j with i < j, the code must increase at least once upon entry to one of the components i+1 through j. The question has become how to hit every such discrete interval with as few positions as possible. In order of increasing j, whenever an interval is still uncovered, cut at its last position. This covers all intervals. Each interval that forces a cut starts after the previous chosen position, so these forcing intervals are disjoint. No cut could have served two of them. That proves optimality.

The [protocol](StablePlan.md) also checks this argument directly on sorted readings. Its two replays concern numerical resolution. There is no assumption that a physical measurement lies between them. The interval arises from the restriction on the code.

Run `python memory/test_stable.py` for both examples, an exhaustive comparison on all 6,561 ordered two-night logs over three values, and larger constructed cases.

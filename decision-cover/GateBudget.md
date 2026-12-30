# How many subject predictions have to change to reverse a trip decision?

Two planners use the same weather scenarios. They agree in each scenario on adequate light L and a clear view of the patch C. Only the predicted presence S of a subject may change. Each variable is binary. A photograph requires all three. A trip earns +1 on success and −1 on failure. Home earns zero. This is a [mathematical example](test_gate_budget.py) with one guaranteed safe route.

Suppose the planners disagree on S on at most a fraction D of the total scenario weight. Also suppose the two joint distributions of (S,L) differ by at most e in total variation, and likewise for (S,C). Total variation is half the sum of absolute differences in the four cell probabilities. We compare predictions with one another. There is no observed truth in this calculation.

**The largest possible margin on both sides of a strict reversal is**

    min(D, (D + 3e)/4, (1 + 6e)/7).

Here the margin is the smaller of the two absolute expected trip utilities, with zero reported if no strict reversal exists. The maximum allows an arbitrary common finite forecast with freely chosen weights. For a particular fixed forecast the expression is an upper bound.

For example, if both pairwise distributions agree exactly and the subject predictions change on 20% of the weight, the two utilities cannot straddle zero by more than .05 on both sides. With no limit on disagreement we recover the [1/7 bound](JointGates.md). Knowing that only the physical prediction changed adds a measurable constraint.

## Upper bound

Name the planner with lower trip utility A, and the other B. Let a,b,c,f be the changes from A to B in the mass with S=1 in the four (L,C) cells 11,10,01,00 respectively. Thus a is the increase in photo probability. A reversal with margin t requires a ≥ t and B's success probability at least (1+t)/2. Since L,C stay fixed on every member,

    |a+b| + |c+f| ≤ e,    |a+c| + |b+f| ≤ e.

The constraints imply b,c ≤ e−a and f ≥ a−e. For the last inequality, use

    2(a−f) = (a+b) − (c+f) + (a+c) − (b+f) ≤ 2e.

Write u = max(0,t−e). The weight of changed members is at least the sum of absolute cell changes, hence at least t+3u. The three cells outside 11 consume at least 3u of total probability. Adding B's success mass gives (1+t)/2 + 3u ≤ 1. Solving these inequalities gives the displayed bound.

## Attainment and a restriction

Take t equal to the bound. Each row below represents a member shared by the two arms. Omit zero weights.

| Weight | L | C | A subject | B subject |
|---|---:|---:|---:|---:|
| t | 1 | 1 | 0 | 1 |
| u | 1 | 0 | 1 | 0 |
| u | 0 | 1 | 1 | 0 |
| u | 0 | 0 | 0 | 1 |
| (1−t)/2 | 1 | 1 | 1 | 1 |
| (1−t)/2 − 3u | 0 | 0 | 0 | 0 |

Both distances are t−u. The expected utilities are −t and +t. With n equally weighted members and D and e given as integer counts divided by n, use the largest positive r with the parity of n and r/n no larger than the bound, or report zero if none exists. Substituting t=r/n gives integer counts throughout. The check enumerates directed changes and shared successes for every such budget through ten members.

## What if the forecast already exists?

If the four light and sight masses m are fixed but divisible, the bound tightens. Take the minimum of the original bound and

    2 m11 − 1,    e + min(m00, m01, m10),

then clamp negative results to zero. The first term requires room for all of B's successes. Each other cell needs room for u. These conditions suffice because we can distribute the shared failures in the last row of the construction across the unused space of all four cells. Shared failures in 11 have no subject.

Even this answer can overstate the margin if members are indivisible. Consider masses (1,1,1,4)/7 in the order 00,01,10,11, one member per cell, with exact pairwise agreement. In 11 a change in presence would have weight 4/7. The matching changes of equal absolute weight in the three other cells are impossible. Split the last weight into two members of weights 1/7 and 3/7 at the same light and sight values. Now the construction attains 1/7 if subject predictions can differ between those members. Duplicating an identical model input does not grant this freedom. The [test](test_gate_budget.py) enumerates every binary prediction pair on both sets of members.

An important restriction applies when e=0. If A's subject prediction is a threshold of an affine function of L and C alone, then B must agree almost surely. Shift the intercept slightly to remove ties while preserving A on the four inputs. Multiply A minus B by this affine score. Each disagreement contributes strictly positively. Yet the expectation must be zero because the two pairwise distributions fix the expectations of S, SL and SC. This argument need not hold with additional weather inputs. The check enumerates all 16 deterministic rules on these four inputs under uniform weights. Only the two opposite parity rules give distinct predictions with exact pairwise agreement.

A reversal in forecast preference does not show which model predicts better, how frequently a reversal occurs or whether a traveler would benefit.

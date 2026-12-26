# Can a shaded difference recover an entire update map?

The [extra action](BranchAction.md) can distinguish constant maps when observing exact state differences. Suppose instead the output F is any fixed nonconstant scalar or vector table on the integers 0 through N. The archive must answer for every starting pair, including equal inputs. A query specifies at most h shared clipped unit steps, followed optionally by a clipped +1 on the second branch only. The output is the exact signed difference of table values, second minus first. The extra action is outside the shared step budget.

## Exact test for full separation

Label each state s by D(s) = F(min(s+1,N)) − F(s). Unlike the [edge refinement](Horizon.md), the two successors of s here are clipped states. At the lower boundary the negative successor is zero, and at the upper boundary the positive successor is N. Neither boundary is an absorbing state.

Two states have the same label at depth h if their D values agree after every shared word of length at most h. Start with D and repeatedly group identical triples of current, negative successor and positive successor labels. This is the same partition argument as for edges, applied to states.

**Every reachable update map is distinguishable exactly when all state labels are distinct.** If two labels agree, the two constant maps to those states answer every query identically. All constant maps are reachable by saturating at zero then moving upward. Conversely, for any two distinct maps choose an input on which they differ. Use that input on both branches. The shared word distinguishing the two resulting labels followed by the extra action produces unequal answers. Thus even equal-input queries alone suffice for full separation. The criterion gives the first horizon at which all maps are distinct, without counting intermediate classes.

## Worst case

Let r be the last state with nonzero D. For any a < b shift a to r with |a−r| identical unit steps. If the shift is downward, b ends at r+(b−a). If upward, it ends there or clips at N. In either case it lies strictly above r, so only the lower endpoint has nonzero D. Because a and r are both at most N−1, at most N−1 steps suffice. This bound is attained when F changes only on its first edge. For N ≥ 2 neither N−1 nor N reaches zero in N−2 steps. For N = 1 the two initial labels already differ. A constant table never separates maps.

At cap 255 this restores all 5,559,936 [reachable updates](RecoveryWindow.md) by 254 shared steps for every nonconstant table. It says nothing about which queries are likely or perceptible. With no extra action all constant maps remain equivalent forever. If one stores the raw state and never needs counterfactual queries this lower bound does not apply.

Run `python contact/test_action_probe.py` to compare refinement against explicit continuations and all map answers on small tables.

## Why the two horizons need separate calculations

For F = (0,0,0,1), all state labels separate after one shared step. The shared-only edge calculation takes two. For F = (0,1,1,1,0,1), the state calculation takes two and the edge calculation takes one. The two targets differ. Shared steps alone can only separate maps up to the equivalence of all constants. With the extra action even constants can be separated. An earlier horizon for the smaller target need not give the horizon for the larger one.

Run `python contact/test_action_distance.py` to check both examples and a [shortest distinguishing word search](action_distance.py) on every binary table through cap seven. The search starts from pairs with different D and traverses shared transitions backward. Breadth-first distance gives the minimum shared steps needed to separate each pair. Taking the maximum gives the first full horizon. The scalar implementation also applies to bounded vector outputs after the [difference-preserving projection](JointObservation.md).

## Two misses at the same site

The [paired results](ActionProbeResults.md) agree at every eight-bit site. Both twelve-bit misses occur at site 7. This explanation follows inspection of the results.

Consider two histories that send every input to zero and one respectively. Each history leaves the branches equal until the final action. The first 32 successive roughness increments in the neural table and the first 88 in the analytic table all equal five. The next increment in each is six. With fewer than 31 or 87 shared steps respectively, both histories must stay inside the corresponding run of fives. No sequence that short distinguishes them. Repeating +1 exactly 31 or 87 times reaches the last five and the first six. The action now distinguishes the two histories. This proves a lower bound matching the full state search in each case.

The shared-only calculation never needs to distinguish two constant maps. Its horizons of 27 and 44 cannot substitute for 31 and 87 here. Run `python contact/test_action_prefix.py` to check the rounded values and enumerate the pairs reachable at each shorter length.

For shorter continuations, see the [exact class count](ActionCount.md) and [planned archive width comparison](ActionCountPlan.md).

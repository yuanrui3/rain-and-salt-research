# What if the next action affects only one branch?

The [known-pair record](KnownPair.md) merges every equal pair into one class. That is safe while subsequent updates remain identical. Consider an exact signed state difference when the query can also add a single unit to the second branch after any shared continuation. As before, each operation clips to the integers from 0 to N. The extra action is optional.

Take two equal pairs (a,a) and (b,b) with a < b. Add N − b to both branches and then one unit to the second branch only. The second pair stays equal at the cap. The first gives a difference of one. Thus even one optional action after a freely chosen shared continuation separates all N + 1 equal pairs. All unequal pairs were already distinguishable using shared updates alone.

For a starting gap d and known order the exact count becomes

    N + 1 + d(2N + 1 − d)/2.

The upper bound follows by retaining both endpoints. The lower bound counts the distinguishable reachable pairs. For N = 255 and d = 1 the count rises from 256 to 511, increasing the fixed-width requirement from eight to nine bits. For d = 255 it rises from 32,641 to 32,896, increasing the width from 15 to 16 bits.

The position of the extra action matters. If it must happen immediately after the archived sequence and the query ends there, it only distinguishes equal pairs at the cap from those below it. The count above uses the freedom to shift both states first. It concerns exact state contrasts in an invented model. A rendered difference would need its own observation rule.

## One record for every starting pair

When the encoder does not know the initial pair, [shared continuations](ContrastWindow.md) distinguish all nonconstant window maps. To separate two constant maps, apply the same construction above to any starting pair. The extra action therefore restores the full [map count](RecoveryWindow.md). For N = 255, the number of classes rises by 255, from 5,559,681 to 5,559,936. Both fit in 23 bits. Losing distinctions can matter even when it saves no fixed-width bits.

Run `python contact/test_branch_action.py` to check the counts against explicit reachable maps and ordered pairs on short chains. The tests include the timing restriction on the extra action. A separate [internal action calculation](Marked.md) stores both absolute endpoints when more weather follows the action.

For a nonconstant shaded table, see the [state separation proof](ActionProbe.md) and the [planned comparison of horizons](ActionProbePlan.md).

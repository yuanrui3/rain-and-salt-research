# Reusing spare codes for liquid heat

The [restart counterexample](RestartResults.md) needs information about liquid heat. A two-byte record has room for some of it when coverage and frost share a thickness. This construction preserves the two material bytes for the [joint domain](JointBytes.md). It does not store enough information to restart an arbitrary frozen state.

## A disjoint code for liquid

Use ranks 0 through 20,288 for the original frozen pairs. Keep even the pair (0,0) for thin ice. The remaining 45,247 patterns encode nonnegative heat H in [0,1] mm ice equivalent with zero rime. Liquid always renders as (0,0). A liquid code and the frozen rank of (0,0) therefore agree in material inputs while retaining different phase information. The cap of one is a design choice for the example. Both positive save heats in the restart construction lie inside it.

Divide the closed heat interval into L = 45,247 equal bins, assigning interior boundaries to the higher bin and the right endpoint to the last bin. Store 20,289 plus the bin number and return its midpoint. Maximum absolute heat error is 1/(2L) in exact arithmetic. Within this layout the midpoint scheme is minimax for worst absolute heat error. If L reconstructions cover the interval to radius e, the union of their radius-e intervals has length at most 2Le, so e ≥ 1/(2L). This argument fixes the frozen reservation and objective. It does not establish optimality for a time or shading loss.

## Consequence for a fixed cooling block

In the [continuous cell](../transition/cell.py) with constant negative forcing a and liquid damping b > 0, the time in hours to any positive thickness threshold d is

    T(H) = log(1+bH/|a|)/b + d/|a|.

Its derivative is 1/(|a|+bH). At the specified cold forcing |a| = 5243/8500, the absolute timing error from decoding once is at most 3600 × 8500/(2L × 5243) seconds, below 0.065 seconds. This includes the first source-byte threshold. On a ten-second observation grid, rounding each continuous crossing upward can separate the observed times by one tick even when the continuous error is small. This statement assumes both events remain inside the observation window and concerns sampling the continuous solution. It does not certify the discrete solver.

There is no such uniform bound for arbitrarily weak cooling. The construction also excludes heat outside the interval, nonzero rime on liquid, records mixing independent coverage and frost, and future physical recovery of the frozen cells. Every code is occupied, so detecting corrupt data and handling exceptions require an external policy. An application must know the format. This is a two-byte mathematical layout, without an engine benchmark.

Run `python normal-geometry/test_heat_reserve.py` for the full code space, interval boundaries and the timing bound.

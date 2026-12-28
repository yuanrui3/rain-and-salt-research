# Replaying a ranking when the last bits change

Each storm pair supplies four possible differences in loss between two methods. The [archive](sweep-costs.txt) stores all 7,872 differences as hexadecimal binary64 numbers, with the original pair, fold and order labels. The [capture](sweep_capture.py) recomputes them from the same inspected synthetic inputs. The complete reproduction checks that regeneration is byte-identical. A different numerical environment may fail this stricter check.

To check the optimization separately from the simulation, run `python -B observations/sweep_replay.py` from the repository root. It needs only the standard library. The archived replay produced [the same report](sweep-replay.txt) with Python 3.9.6, 3.12.1 and 3.15.3 on one machine. This checks interpreter versions on one operating system. We did not test other hardware or operating systems.

## What can move without changing a decision?

If every paired cost changes by at most δ, any assigned mean changes by at most δ. The same bound holds for the minimum and maximum because the feasible assignments stay fixed. For an endpoint g and tie tolerance ε, the distance to the nearest decision boundary is ||g| − ε|. Any perturbation strictly below that distance preserves the classification.

The last column of the replay report takes the minimum over both ends and all 48 count tables for each comparison and rounds the radius down in units of 10⁻²⁴. Across comparisons the smallest margins exceeded 3.69 × 10⁻⁶ for absolute error and 6.51 × 10⁻⁹ for squared drift. These margins protect signs. They cannot guarantee an [exact tie](SweepExact.md).

## Changing the reduction

We recomputed the mean losses with the same light arrays, traversing each row in reverse with a compensated sum. Of 7,872 paired costs, 850 changed, all for squared drift. The maximum absolute change was below 8.48 × 10⁻²². Packed squared drift against main had 105 flat rows instead of 104 before the final rounding. The rounded flat count stayed at 105. A separate check summed the binary entries as integers and rounded each mean once. It reproduced the [sensitivity table](sweep-sum.txt).

The [plan](SweepReplayPlan.md) holds the fits and light responses fixed. The radius applies when the input perturbation is bounded. It does not predict how large a change a different renderer or machine would produce.

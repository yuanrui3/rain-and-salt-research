# A low bank can miss a flood

**When did the passage open?** It mattered in 5 of 360 paired histories. In the other 355 pairs, the banks finished with identical moisture. Both branches saw exactly the same sequence of water levels and ended with the passage open.

[Design published before scoring](https://github.com/yuanrui3/rain-and-salt-research/blob/2b6c6531b97f4138b6af108bf55fb0dbef054fdf/spill/GatePlan.md) · [All counts and first witnesses](gate.txt) · [Proof and related work](PassageLemma.md)

![At tick three the source reaches the ringed site only if the passage is open. Final moisture is 1/8 versus 1/32.](gate.svg)

The figure shows the first pair with the largest gap. Inputs of +3, −3, +2, −2, 0, 0 produce levels of 3, 0, 2, 0, 0, 0. The first pulse reaches the wall crest in both branches. The smaller pulse reaches site (2,0) only through the open passage. By the time the other passage opens at tick 4 the water is gone. Each subsequent dry tick halves moisture. The last reset to 1 was at tick 3 versus tick 1, leaving a gap of **3/32**.

## How often did the timing matter?

The test pairs every ordering of the six fixed inputs with itself. In one branch the passage stays open. In the other it opens before tick 4. The 16 sites remain in place. Water comes from one source on a triangulated graph. The highest barrier or terrain point on the lowest accessible path determines the required level. Equality counts as contact.

| Histories by overflow | Pairs with a difference | Site differences | Largest gap |
|---|---:|---:|---:|
| Positive | 4 / 180 | 16 / 2,880 | 1/16 |
| Zero | 1 / 180 | 6 / 2,880 | 3/32 |
| All | 5 / 360 | 22 / 5,760 | 3/32 |

The breakdown follows from the frozen final graph comparison. The final graph in the edited branch is exactly the always-open graph. These frequencies reflect a six-tick enumeration, with no interpretation as field probabilities.

## Reconstructing the marks after a skip

A site can be at the right height and still be cut off. Across this particular terrain, the always-open graph gives the same answer as height alone. There is a path along row 1 and then vertically to any destination with no crest above that destination. When the passage is closed, every path to the far bank must also clear height 3.

| Schedule | Reconstruction | Histories with errors / 360 | Site errors / 5,760 | Maximum gap |
|---|---|---:|---:|---:|
| Always open | All five methods | 0 | 0 | 0 |
| Always closed | Height alone | 195 | 870 | 31/32 |
| Always closed | Each of the other four | 0 | 0 | 0 |
| Opens at tick 4 | Height alone | 5 | 22 | 3/32 |
| Opens at tick 4 | Initial graph throughout | 190 | 848 | 31/32 |
| Opens at tick 4 | Final graph throughout | 5 | 22 | 3/32 |
| Opens at tick 4 | Retained levels with timestamps | 0 | 0 | 0 |
| Opens at tick 4 | Separate records on either side of the edit | 0 | 0 | 0 |

Freezing the initial graph could only understate moisture. Freezing the final graph could only overstate it. The full [table](gate.txt) gives both overflow strata for each reconstruction and the lexicographically first history and site at every nonzero maximum.

**One record list was sufficient here.** An opening can only lower the required water level. If a later level matches or exceeds an earlier one, it reaches every site reached by the earlier level. We can discard the earlier event as long as we test each surviving level with the geometry at its original time. The [proof](PassageLemma.md) gives the conditions. We did not test a closing passage in this comparison.

When we split at the edit, we needed at most three retained entries in total across the two intervals. Static schedules needed at most two. Direct traversal and the interval method agreed exactly on both last wetting tick and moisture across 34,560 mask trials. The mandatory edit makes two masks encode the same partition in the edited case, giving 28,800 distinct history, schedule and partition combinations.

## Fixed material response

The same five histories crossed 10⁻¹² in every channel. The figure's history was the first maximizing history for all four rows. Entries are root mean squares across the 16 sites. Normal differences use Euclidean distance between tangent-space vectors.

| Function | Channel | Above threshold | Maximum |
|---|---|---:|---:|
| Analytic | Roughness | 5 / 360 | 0.02366743 |
| Analytic | Normal | 5 / 360 | 0.00431896 |
| Learned | Roughness | 5 / 360 | 0.02371042 |
| Learned | Normal | 5 / 360 | 0.00422178 |

The functions receive the artificial moisture as a frost input on a training phase. This measures only numerical sensitivity. It establishes neither physical calibration nor visibility in a rendered image. Water levels are prescribed, so no volume is transferred to the sites. The exercise omits the time required for water to move, trapped pools and effects of the passage on the level itself.

## Reproduction and controls

Run `python spill/report_gate.py` and `python spill/audit_gate.py` from the repository root. The first script compares triangle traversal with minimum path thresholds at five levels on each graph. Deliberately letting diagonal edges bypass the barrier changed reachability at level 2. Every ledger prefix conserved water. Scalar and vector material calculations agreed within 10⁻¹² and the constant response gave zero. The second script enumerates event positions independently, uses the explicit path along row 1, scans backward for wet times and reconstructs the archived counts, witnesses and material distances. Run `python spill/gate_figure.py` to emit the SVG.

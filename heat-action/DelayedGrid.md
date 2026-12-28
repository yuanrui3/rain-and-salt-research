# Even every 32-bit boundary leaves a collision

At −4 °C, a decoder given only the initial heat’s grid interval must miss **at least 176 of 541 timestamps** for some heat in that interval. This holds even if every boundary of the original 32-bit grid is available. The decoder can know the cooling law, the time of the pulse and the exact heating rule.

The obstruction is the [assumed survival rule](Delayed.md). Either all the rime remains after partial melting or all of it disappears at complete melting. We consider real initial heats and a deterministic decoder that must return one sequence of canonical symbols for each stored index.

| Air | Cell on the 16-bit grid | Cell on the 32-bit grid | Distance to nearest 32-bit boundary in cell widths | Different timestamps | Worst-case lower bound |
|---|---:|---:|---:|---:|---:|
| −2 °C | 12,482 | 818,087,689 | 0.069319 | 261 | 131 |
| −3 °C | 17,145 | 1,123,648,027 | 0.238046 | 332 | 166 |
| −4 °C | 21,817 | 1,429,870,374 | 0.005538 | 351 | 176 |

Cell i lies between i/M and (i + 1)/M with M = 2ᵇ − 1. Each critical heat lies strictly inside the indicated cell on each grid. Boundary ownership is irrelevant.

## Why both sequences occur in the cell

The temperature-specific threshold is interior, so heats arbitrarily close on either side share a grid interval. Each one-sided heat and rime trajectory tends to its corresponding limit. The unrounded channel limits avoid all rounding ties. There are only 541 observation times, so we can choose heats close enough that **every** rounded observation matches its respective limit. This establishes two attainable sequences. We never require the decoder to evaluate the threshold itself.

At each differing timestamp, one predicted symbol must be wrong for at least one of these sequences. Adding the two mistake counts gives at least the number of differences. The larger count must therefore reach at least half that number, rounded upward. The proof allows a decoder to invent an arbitrary sequence. It applies to the specified interval encoders even with unlimited table entries on those grids.

## Exact checks and scope

The [calculation](delayed_grid.py) encloses exp(x) for the required nonnegative arguments by summing degrees 0 through 39. The first omitted term is x⁴⁰/40!. Subsequent term ratios are at most x/41, giving a geometric upper bound for the tail. We use exact fractions, invert these bounds for negative exponents and check both symbol channels at each timestamp. No cell placement or byte decision was unresolved. The counts agree with the [decimal and solver checks](Delayed.md).

[Plan](DelayedGridPlan.md) · [Output](delayed-grid.txt). Run `python -B heat-action/delayed_grid.py`. Placement rows give temperature, bit count, zero-based cell and a rounded lower bound on clearance in cell widths.

One extra flag identifying the side of a known threshold would distinguish these two sequences. That observation does not guarantee accurate replay throughout the rest of the cell or across unknown future actions. The result also does not cover arbitrary encoders, initial heats already restricted to grid points, a continuous melt rule or perceived image quality.

[Gradual removal](DelayedFraction.md) changes the result in the same six grid cells.

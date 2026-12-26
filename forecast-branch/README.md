# Saving before the weather is known

A player saves a liquid pond. The next two hours may be colder or milder than expected. The save must be the same regardless of which forecast occurs. Once the weather is known, the decoder may use it.

The [study protocol](Plan.md) compares three information settings. An informed encoder knows both the initial heat and the upcoming weather. A second encoder knows only the heat and the menu of possible forecasts, but its decoder can choose a different representative heat for each forecast. A third must return a single heat value for every forecast. The distinction matters if different parts of the simulation need a consistent restored state.

This study follows the [one-forecast storage bounds](../normal-geometry/RadiusResults.md). The menu is deliberately small. A guarantee over it does not carry over to arbitrary forcing or changing weather within an event.

## What changes when the forecast arrives late?

**One mismatched observation suffices when saving with the forecast. Two are necessary and sufficient when saving before it.** These are worst cases among 721 observations over two hours of synthetic cooling.

With advance knowledge, the most demanding of the three forecasts needs 30,891 liquid codes to guarantee at most one mismatch. A shared save needs at least 48,963 even if the decoder can output any sequence. That exceeds the 45,247 available codes by 3,716. The decoder can learn which weather occurred after loading, but by then the distinctions lost at save time are gone.

Allowing each forecast its own representative heat meets the 48,963 bound exactly. Requiring one consistent restored heat costs 51,574 codes, an extra 2,611. Allow two mismatches and a common heat needs only 27,217 codes. That fits the same two-byte layout with all frozen codes reserved.

This is an information limit under a specified error measure. It says nothing about whether a player would notice either mismatch. It also excludes the cost of storing and searching the codebook.

[Full results](Results.md) · [Scorer](score.py) · [Independent cover checks](audit_cover.py)

Run `python forecast-branch/score.py` to reproduce the tables and `python forecast-branch/check_results.py` to check the reported comparisons.

The [finite table protocol](../finite-save/README.md) tests whether rounding the stored boundaries or representative heats breaks the guarantee.

## Interfaces

Use discrete changes along the initial heat axis. A transition records a nonempty set of (forecast index, observation index) pairs. Indices 0, 1 and 2 refer to air temperatures −2, −3 and −4 °C. Time indices range from 0 to 720. The number of possible joint paths is the transition count plus one. If many events occur at one heat, they form one transition. No material symbol returns to a previous value at the same coordinate after a change.

Given ordered transitions and an integer radius, compute a lower bound for any decoder, and two upper bounds using reachable representatives. For numerical isolation reuse the formulas in [the continuous model](../transition/cell.py), [single-forecast trace count](../normal-geometry/TraceCapacityPlan.md) and [heat replay](../heat-replay/Plan.md). The older trace scorer hardcodes the −3 °C branch. Its rates cannot be copied unchanged to other branches.

## A small example

Consider two branches with two binary timestamps each. Reading from left to right increases initial heat. Each column records the two symbols of one possible cooling history.

| Heat class | Forecast A | Forecast B |
|---|---|---|
| 0 | 11 | 11 |
| 1 | 11 | 01 |
| 2 | 11 | 00 |
| 3 | 01 | 00 |
| 4 | 00 | 00 |

Allow one mismatched timestamp per realized forecast. One code can serve all five classes if the decoder chooses class 3 for A and class 1 for B. Requiring a common heat makes one code impossible. The only center compatible with both endpoints in A is class 3, while B needs class 1. This example shows why a decoder that restores a physical state has a different constraint from one that only predicts what will be seen.

Run `python forecast-branch/test_cover.py` for this example and the exhaustive controls. It is an invented path. The table contains no pond outcomes.

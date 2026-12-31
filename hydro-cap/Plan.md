# H2 · Does a reusable forcing summary survive saturation?

Supplement to the linear H1 diagnostic. This is a reduced mathematical comparison, not a second application trial. Written before computing numerical examples or running a solver. It leaves H1 unchanged and does not presume its deployment screen passes. No saved game state, engine execution, fitted outcomes, evaluation groups or parameter search.

## Fixed regime

A one-hour step represents a warm cell with constant area, no snow, evaporation, external groundwater feed or seepage. Use equivalent mm over the same fixed area for both stocks and all cumulative transfers. Soil capacity 135, onset of recharge 75.6, excess capacity C = 59.4. Initial excess X lies in [0,C]. Groundwater G is nonnegative. Put r = exp(−1/48), s = exp(−1/840). For pre-infiltration water P ≥ 0 mm, admit p = min(10,P) to the capacity test and report P−p as rate-limited runoff. For the theoretical lower bound use only 0 < P < 10. The update is

    W = min(C, X+p)
    R = P + X − W
    D = (1−r) W
    Xnext = r W
    Q = (1−s) (G+D)
    Gnext = s (G+D).

R is total runoff produced on land. D is internal recharge. Q is groundwater release before any routing. Do not equate R with a pond overflow. Rates and capacity are applied before recharge. Every step must preserve X + G + P = Xnext + Gnext + R + Q. Full cold-weather, partial-hour, changing-area, shoreline and atmospheric processes are outside the model.

## Analytical questions

1. Can two storms give the same terminal soil stock and total rainfall but different runoff? Compare (10,5) and (5,10) at initial X = C−8 and common G = 65. Check both upper cap conditions and all four differences (soil, groundwater, runoff, release) independently. Use no score threshold.
2. Derive an associative summary of the terminal soil function of the starting state for an arbitrary number of hours. Distinguish a nonlinear summary from a collection of linear input moments.
3. Seek a lower bound for representing total runoff for all initial soil states using a forcing-only vector of linear measurements. Inspect first saturation thresholds on an open set with strictly decreasing interior thresholds. Determine whether they identify all hourly inputs. Supply an explicit admissible family with fixed length n = 24 as a check. Keep the number of initial conditions needed by the argument explicit. Do not generalize the result to a fixed initial state, approximate recovery, bit budgets, finite training tables or dynamics without saturation.

## Later powered checks

Verify the reduction against an independent transfer ledger and a direct uncapped affine envelope, including exact rate and storage ties, no rain, and the two manufactured sequences. For n = 24 use target thresholds C−i/4 for hour i from 1 to 24. Check all 25 open intervals using interior points, compare cumulative runoff slopes with first-contact predictions and invert thresholds to inputs. Test reversal, identity and associativity of block summaries and a negative control swapping chronology. Require maximum absolute error ≤1e−9 mm and slope error ≤1e−9, keep any failure. Report hand identities separately from computational outcomes. No learned scores or game actions. Do not start powered tests while the local power rule defers them.

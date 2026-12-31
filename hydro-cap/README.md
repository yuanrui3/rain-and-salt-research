# When the soil fills

The [one-hour update](Plan.md) admits rain subject to a rate limit and a storage cap, then transfers water from soil to groundwater. In this model, two storms can agree on final soil water yet shed different amounts of runoff. We ask what a stored forecast must retain to answer several kinds of questions.

| Target | Analysis | Checks |
|---|---|---|
| Final soil and runoff as starting conditions vary | [Ordered saturation](Runoff.md), [arbitrary hourly inputs](General.md) | [Transfer design](CheckPlan.md), [ledger](verify.py) |
| Best worst-case runoff error for one fewer continuous coordinate | [Bound](Width.md), [scope](WidthPlan.md), [restricted initial conditions](Domain.md), [domain design](DomainPlan.md) | [Constants](constants.py), [range](check_domain.py), [decoder](domain_verify.py) |
| A visit with two thresholds | [Decision](Choice.md), [common unknown start](Shared.md), [shared-state design](SharedPlan.md) | [Decision examples](check_choice.py), [closed intervals](check_shared.py) |
| Value of keeping trajectories together | [Two-hour regret](Dependence.md), [design](DependencePlan.md), [four-hour windows](Window.md), [window design](WindowPlan.md) | [Expected scores](check_dependence.py), [histograms and rank](check_window.py) |
| Does any single rainfall window reveal the decision? | [Point rates](Knots.md), [arbitrary intervals](Continuous.md), [pulse design](ContinuousPlan.md) | [Triangles](check_knots.py), [cancellations](check_continuous.py) |
| How many separate rainfall windows suffice? | [Three histograms](Three.md), [design](ThreePlan.md) | [Rank and spacing](check_three.py) |
| How precise must the starting stock be? | [Decision sensitivity](Stock.md), [disturbance design](StockPlan.md) | [Reachability and margins](check_stock.py) |
| Can a wrong response hide a wrong forecast? | [Paired forcing](Swap.md), [design](SwapPlan.md) | [Prefix and water checks](check_swap.py) |
| Timing unknown within a reported total | [Sharp bounds](Timing.md), [design](TimingPlan.md) | [Rational controls](timing_verify.py) |
| Timing when the rain rate can exceed intake | [Bypass](Bypass.md), [extension](BypassPlan.md), [test design](BypassCheckPlan.md) | [Separate ledger](bypass_verify.py) |
| What a trajectory residual can protect | [Signed errors](Residual.md), [design](ResidualPlan.md) | [Decision margin](check_margin.py) |

The results apply to a warm, fixed-area reduction. Total runoff means water leaving the land surface before further routing. The coordinate bound concerns exact real numbers, with no implied storage cost in bytes. The outing thresholds are illustrative. The [continuous model](../hydrology/README.md) investigates a different regime without saturation.

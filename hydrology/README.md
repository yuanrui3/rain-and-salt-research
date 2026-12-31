# Soil moisture between forecast hours

A predictor of tomorrow's soil can fail because it received too little information, because its equations are inaccurate or because it evaluated the equations poorly. These checks separate those questions. They concern constructed storms and two water stores. The inputs are prescribed infiltration after losses, so the linear example cannot predict surface runoff.

| Question | Analysis | Reproduction |
|---|---|---|
| What can three rate samples miss? | [Indistinguishable storms](Sensors.md), [fitting structure](Structure.md) | [Separation](check_bound.py), [rank and balance](check_structure.py) |
| How much water can a correct total misallocate? | [Three accounts](Allocation.md), [design](AllocationPlan.md) | [Exact bounds](check_allocation.py) |
| Which histories have identical terminal summaries? | [Three integrals](Moments.md), [design](MomentPlan.md) | [Composition](moments.py), [independent check](check_moments.py) |
| Does a forecast use information after the shutter? | [Causality](Causality.md), [design](CausalityPlan.md) | [Prefix control](prefix.py) |
| Can the choice of a trip change? | [Noon visit](Choice.md), [decision margins](ClockChoicePlan.md) | [Hand cases](noon.py), [cutoffs](check_clock.py) |
| Where should rate samples be placed? | [Bounded errors](Noise.md), [one horizon](NoisePlan.md), [two horizons](Clock.md), [clock design](ClockPlan.md) | [Weights](check_noise.py), [two clocks](check_clock.py) |
| Can the same forecast survive a stop? | [Physical restart](Restart.md), [two input classes](RestartPlan.md), [memory](Memory.md), [inverse design](MemoryPlan.md) | [Half-day composition](check_restart.py), [precision](check_memory.py) |
| Can saved errors be kept small? | [Groundwater and release](Dual.md) | [Optimality certificate](check_dual.py) |
| Can stable estimates conserve water? | [Joint limits](Joint.md), [design](JointPlan.md) | [Conservation](check_joint.py) |
| Why log irrigation? | [An intervention at noon](Pulse.md), [design](PulsePlan.md) | [Two histories](check_pulse.py) |
| Which checks protect a fitted result? | [Results](Results.md), [protocol](Plan.md), [independent audit](AuditPlan.md) | [Neural fits](hydro.py), [independent scores](audit.py), [table checks](check_report.py) |
| What can happen between training points? | [Residual allowance](ResidualAuditPlan.md), [derivation](Curvature.md), [control design](CurvaturePlan.md) | [Fitted residuals](residual_audit.py), [analytical controls](check_curvature.py) |

The separate [hourly model](../hydro-cap/README.md) adds saturation. Its discrete update, input convention and units of time differ from this continuous model. The analytical calculations do not establish a gain from fitting a predictor.

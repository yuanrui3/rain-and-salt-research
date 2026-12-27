# Does keeping the best four lamps for prediction also protect the normal?

This is a retrospective decision analysis of the [known missing observation table](LostLight.md). The table and an illustrative reversal have already been inspected. This extension fixes the comparisons before calculating decision costs. No new empirical samples or held-out tests are claimed.

Assume that a target light has been reserved and that exactly four of the five other observations may be retained. Use both known noise models separately. For each target choose the erased ID by three rules using only design information.

* Minimize prediction variance P².
* Minimize lateral variance Y².
* Minimize the larger of the two variance ratios to their respective attainable minima among these five choices.

List every tied choice. Normalize within target and noise model. For each choice report both standard error ratios relative to the attainable minima. Report the number of target groups where the two single-objective optima are disjoint, their worst cross-objective ratios over all tied choices and the worst balanced ratio. Verify by exact rational comparisons and a separate exhaustive floating-point search on the four-row matrices. A numerical tie threshold of 1e-10 absolute plus relative on variance ratios is only a check. Flag any disagreement with the exact winners.

Additionally classify the ten unordered pairs of erasures per target as agreeing in order, reversing, tied on Y only, tied on P only or tied on both by exact arithmetic. Report counts per target and total per noise model. These dependent comparisons are a census of this toy design, not independent trials. No extrapolation to other lamps, clipping, shadows, correspondence errors, roughness or learned performance.

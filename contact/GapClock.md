# A skipped reading still takes time

Suppose an ordered pair of possible histories is known. We need to decide which occurred from noisy codes. For the bounded Markov error in [the likelihood study](GapLikelihood.md), a missing frame and a missing transition give different answers. A skip must specify which one disappears.

In the [clock test](GapClockPlan.md), A sees endpoints with one noise transition. B sees the same endpoints with two transitions. C sees all three readings with two transitions. Over the 729 ordered signal pairs, C had higher optimal error than A in 148 cases at each prior. For example, with equal priors and signals 111 and 112, A gives 5/18 and B and C both give 31/108. The extra transition accounts for the entire increase.

C never lost against B. For each endpoint observation, sum the smaller prior-weighted mass over possible middle codes. That sum cannot exceed either world's summed mass, so it cannot exceed their minimum. C strictly improved in 624 cases with equal priors and 684 with first-world prior 1/3. With independent uniform errors, A and B coincided throughout. The [calculation](gap_clock.py) and [exact results](gap-clock.txt) include both controls and the three previously examined action pairs. On those pairs the equal-prior endpoint risk rose from 1/18 to approximately 1/7 when one transition became 17.

## Where should one extra reading go?

With 18 fixed stamps numbered 0 through 17, expose both endpoints and one intermediate stamp. Use transition powers for each elapsed gap. Under equal priors the individual optima were 16 for neural 251, 4 for reference 142 and 12 for reference 251. The best single shared stamp was 12, giving mean error 3.86%. The choice stayed at 12 with first-world prior 1/3, giving 2.57%. A separate choice for each pair saved 1.31 and 0.86 percentage points respectively.

Counting one transition per visible interval instead predicted zero error for 11 tied shared choices. Taking the first, stamp 2, gave 8.20% and 6.53% when evaluated with the correct clock and classifier. Stamp 12 was itself among the ties. The shorter clock discarded useful ranking information. Its regret depends on the tie rule.

These are synthetic oracle diagnostics on selected conflicts. The classifier knows the candidate pair even when the schedule is shared. Neither the sensor clock nor the frequency of such conflicts was measured in a game. See the [schedule plan](GapSchedulePlan.md), [matrix and integer checks](gap_schedule.py) and [ties and exact regrets](gap-schedule.txt).

An [adaptive schedule](GapAdaptive.md) can condition on the initial reading.

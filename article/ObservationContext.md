# What counts as a recoverable observation?

Suppose a site is obscured. Does it stay obscured throughout the walk, can the gap move, or can the camera lose only one reading in total? Those are three different observation rules. The number of missing readings in a frame alone cannot tell us which one applies.

## Relation to earlier work

A prescribed walk poses the state identification question behind [preset distinguishing sequences, as formulated by Panteleev on page 2](https://arxiv.org/pdf/1412.0034#page=2). A single input sequence must produce distinct output records from the candidate starting states. We include a reading before the first move. The state we seek is the initial shift among 33 possibilities, even if later states could coincide.

[Liu and colleagues, problem Pₛ](https://arxiv.org/pdf/1507.07205#page=6) study how to place sensors so structural observability of a linear system survives any single sensor failure. [Jungers, Kundu and Heemels, definitions 2 and 3](https://arxiv.org/pdf/1609.05840#page=5) describe allowed loss sequences with an automaton and ask about observability under every such sequence. Their model can lose a full output at a time. Here a subset of material locations may be missing and the decoder knows which ones.

The closest abstraction for a fixed walk is a list of allowed sets of surviving coordinates. [Gonen and colleagues, definition 1](https://arxiv.org/pdf/2005.06947#page=1) use these sets to specify which symbols must suffice for decoding. They optimize alphabet size under a coding constraint. Our rounded material already determines every reading. We choose where and when to observe it.

## A direct test for the material table

Take two candidate shifts. At visit t let Dₜ be the set of selected locations giving different readings for those shifts. Write Eₜ for the known missing locations. The candidates give identical surviving records precisely when Dₜ is contained in Eₜ at every visit. To recover every shift, rule out such a loss sequence for **every pair** of candidates.

| Allowed losses | Condition to distinguish a particular pair under every allowed loss |
|---|---|
| Up to b fixed sites missing throughout | More than b distinct sites occur in the union of the Dₜ. |
| Up to b sites missing at each visit, with no constraint across visits | At some visit Dₜ contains more than b sites. |
| At most one individual reading lost over the whole walk | The sum of the sizes of the Dₜ exceeds one. |

For each row, if the condition fails, hide all differing entries using that row’s allowed pattern. If it holds, at least one differing entry must remain. For example, a difference at the same location twice can survive the loss of one reading in total. Losing that location throughout hides both differences.

In the [rounded roughness example](../contact/ChangingLoss.md) the three sets are {4}, {0} and {0}. A single fixed loss cannot hide both locations. Losing site 4 at the start and site 0 on both later visits hides every distinction. This argument assumes exact remaining readings. A missing site with a known index and an incorrect reading with an unknown index require different tests.

Our result is the [change from eight to nine required sites](Readings.md) on four specified synthetic material phases and the explicit collision under a realizable walk. One set of locations must work for each known phase and every allowed path reaching a span of two within 16 ticks. We make no priority claim for the pairwise criterion or for distinguishing fixed from changing losses. The material experiment does not estimate a camera’s loss process.

Run `python -B article/test_observation_context.py`. The [check](test_observation_context.py) follows the [verification plan](ObservationCheckPlan.md). It projects both records directly for all 512 binary difference patterns on three sites over three visits, tests budgets zero through three and verifies the locations in the example. These small checks illustrate the argument. They add no new surface measurements.

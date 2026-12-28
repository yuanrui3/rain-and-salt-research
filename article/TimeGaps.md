# What changed while the player was away?

Suppose a player leaves a frozen pond, checks a camera once, and returns. A change in the final image can have several causes. A test that changes all of them at once cannot say which part of the simulation needs attention.

| Change one thing | Hold fixed | Diagnostic |
|---|---|---|
| Move the intermediate camera check | Starting state, weather timeline, actions, return time and final view | Compare a read-only preview with a preview saved as the next starting state. |
| Lose one sensor observation | Physical history and remaining measurements | Compare the flag saved at each remaining observation with a flag recomputed using the last available sample. |
| Lose the stored mark | Contact and physical history | Check capacity and object identity before crediting the weather with removing a trace. |
| Change illumination | Surface states, site identities and response law | Evaluate the same sites under common light, then under a fixed field of local lights. |

The [pond preview experiment](../observations/README.md) isolates the first mechanism. The read-only preview had zero schedule drift by construction, yet its coarse prediction still missed the reference. Saving the preview changed the response and improved the coarse error at both tested times. For the learned correction, saving the preview worsened the error at both times. A more repeatable update need not be more accurate.

A [second clock](../observations/PreviewLight.md) controls when the lights sample the surface. We continued the weather from copies of the saved endpoints. With the learned update and a discarded preview, reversing the lamp order between visits produced a difference in 75 of 164 pairs although the endpoints were identical. Simultaneous readings gave zero. The converse occurred with the coarse solver and a saved preview. Six branches changed thickness, but [all six lay outside the reference coverage mask](../observations/PreviewBlend.md). The simulated lighting could hide a change in storage or suggest one where none occurred.

The [warming flag](../frost-line/TrendResults.md) illustrates the second. With temperatures of 1, 0 and 1, the last visit records warming. If the middle observation is missing, the same last visit records no rise. A saved flag can preserve a comparison with a reading the log no longer contains. That advantage says nothing about how the temperature actually changed between visits.

In the [constructed contact test](../contact/Evidence.md), an independent physical reading remained available after the record was displaced. Without that reading the disappearance of a mark from storage could be confused with physical recovery.

An [isolated contact simulation](../contact/PilotResults.md) also shows why one force reading is insufficient. The load dropped out for one tick 103 times before the final release. The surface retained its indentation after the display queue lost the record because the model explicitly preserves plastic deformation. This tests the separation of the two records. Real soil recovery remains unmeasured.

The [lighting test](../normal-geometry/LocalResults.md) isolates the last mechanism. Every high direction shared across the full eight-bit sample gave the same ranking. Different directions at different sites could reverse it, even though each site's direction stayed fixed throughout the replay. This establishes a possible measurement effect on synthetic fields. It does not establish that anyone could see the change.

These examples use different datasets. Together they motivate separate logs for observation timestamps, committed updates, eviction events and lighting at registered sites. They cannot attribute a discrepancy in a particular game capture without those controls.

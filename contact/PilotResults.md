# The contact ended, the trace was evicted, and the indentation stayed

The isolated numerical pilot passed its [frozen checks](PilotPlan.md). This tests whether a logger and simulation keep three different events separate. The contact model explicitly retains plastic deformation and never reads the display queue. The result verifies that design in one controlled case. It cannot validate real soil behavior or contact in a production game.

## What the four runs showed

One millisecond separated successive ticks. In both hit runs, the first loaded interval began at tick 554 and the last at 1499. There were 843 loaded intervals with 103 one-tick interruptions. Neither miss loaded the tile. The interruptions matter because the first zero-force reading would give a premature release time.

After the final loaded interval, both hits had seven unloaded ticks before sustained clearance. One of those seven still had a contact manifold. The largest gap over the seven was 98.226 µm. The minimum throughout the subsequent clear interval was 128.109 µm. The reporting threshold was 100 µm. These are summaries of the archived numerical runs. No image was rendered, so eviction says nothing about when a visible mark disappeared.

| Event | Tick and phase | Observation |
|---|---|---|
| Last loaded interval | 1499, post-update | Hit minus miss indentation was 209.903 µm under both policies |
| First sustained clearance | 1507, pre-step | At least 100 µm of clearance and no contact through tick 3999 |
| Before storage traffic | 2499, post-update | Both differences remained 209.903 µm |
| Trace eviction | 2700, post-event | Only the two-record hit queue lost the contact record. Both differences remained 209.903 µm |
| Last observation | 3999, post-update | Both differences remained 209.903 µm |

The effect cleared the 1 µm reporting threshold at every required checkpoint. No tile reached the 2 mm cap. Both hits produced a maximum penetration of 92.126 µm, total reaction impulse of 4.706707 N s and peak estimated pressure of 70.237 kPa. That pressure uses projected overlap, not true microscopic contact area. The two capacity variants are deterministic controls, not independent replicates.

## Independent check and scope

An independent reader checked all 16,000 tick samples and 6,752 manifold point records without repeating the simulation. For each command the complete logged physical histories matched across capacities, giving zero maximum differences in all compared channels. The largest vertical impulse-balance residual was below 10⁻¹⁷ N s. The reader verified the rectangular contact hull, terrain recurrence, collider update, rounded exports and FIFO events. The same solver supplies the measurements, so the independent check concerns the records and arithmetic.

The eligibility document was fixed and shared with the collector before stepping. Its public release followed collection. This summary depends on nonpublic build inputs and logs. The public reproduction suite does not regenerate this pilot. No recovery time or visible lifetime can be estimated from this run.

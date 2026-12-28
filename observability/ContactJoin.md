# When matching levels still identify the wrong run

In a constructed example, **1,440 assignments matched every final level**. Only one matched the planned run identifiers. To see why, take two commands, two storage capacities and two update schedules. Each of the eight resulting physical streams supplies a final reading at one site. Two shader roles report that same reading. The physical streams and the frames must describe the same runs for a comparison to make sense.

## Eight readings, two distinct values

At second 12, six physical streams reported 1,000 µm. The two with limited capacity and a split schedule reported 1,040 µm. The final hit-minus-miss effect was zero in every schedule and capacity. Matching just that effect would have hidden the 40 µm shift. It was inserted deliberately in both branches. It tells us nothing about the effect of changing a real solver’s update frequency.

The [contact reader](../contact/Witness.md) checks four physical branches per schedule. The [storage and view reader](StorageControlPlan.md) checks both shader roles under both capacities. Neither sees the outer labels on the physical streams. We held all other fields fixed and permuted those labels.

| Required agreement | Assignments remaining |
|---|---:|
| Both separate checks pass | 40,320 |
| Also match every final level by label | 1,440 |
| Also match every planned run and both view roles | 1 |

The counts follow from 8! and 6! × 2!. We also enumerated the assignments and ran all 28 single swaps through the complete check. A matching label tests consistency. It cannot prove that a logger recorded the right event.

## What the joint check adds

The [reader](contact_join.py) joins by schedule, command and capacity. It verifies the declared run and state identifiers, physical level, assessment time, common site, common initial level and the fixed command and storage plan. At every physical sample it compares post-event queue contents with the reported retention flag, occupancy and eviction reason. The limited hit loses its record at second 6. Physical samples continue through second 12.

The table groups all eleven [planned faults](ContactJoinPlan.md). “Pass” means the specified reader accepted the altered input. The separate checks have different scopes.

| Alteration | Physical | Storage and views | Joined |
|---|---|---|---|
| State mismatch, wrong or missing level, duplicate or missing run, or changed physical site | Pass | Pass | Reject |
| Shift dummy insertion throughout the view plan and logs, or exchange the two command lists throughout the view bundle | Pass | Pass | Reject |
| Wrong frame time or missing view capacity | Pass | Reject | Reject |
| Missing pressure on a reported hit | Reject | Pass | Reject |

In a separate occlusion control, losing sight of the site in one branch made the image comparison unavailable. The physical readings stayed available. This fixture holds geometry fixed and supplies no images. It checks bookkeeping, not real contact, surface recovery or visual quality. It is distinct from the [numerical pilot](../contact/PilotResults.md).

Run `python -B observability/test_contact_join.py`. The [output](contact_join.txt) lists the assignment counts followed by each fault and the acceptance flags in table order by column. The tests also check reordered inputs, both shader bindings, initial levels, integer clocks and zero film.

A [separate check of applied commands](Dispatch.md) tests whether a press occurred on schedule even when total duration and endpoint state agree.

[A synthetic camera check](ContactProjection.md) asks whether a projected feature shift could also be explained by an error in registration.

# The six saved readings failed 105 seconds later

A [record of six fixed readings](RingPixels.md) distinguished two weather orders at 120 seconds after a simulated time skip. We froze those positions and varied the time of the reading. At 225 seconds, **87 of the same 9,216 opposing pairs** could give identical six-byte observations. The full registered panel separated all of them.

We kept the gain at one, allowed 1% independent brightness error and rounded to linear bytes. Each panel uses four lamps and 16 sites. All lamps observe simultaneously. We reused the same 16 training surfaces, three update schedules and two materials. No new surfaces were tested. The shift changes frost through continued decay under the same weather.

## How many candidate pairs can give identical readings?

| Record | 15 s | 85 s | 120 s | 155 s | 225 s | Any common time | Any time pair |
|---|---:|---:|---:|---:|---:|---:|---:|
| Two selected ranks, known surface | 0 | 0 | 0 | 12 | 12 | 12 | 14 |
| Two selected ranks and the group bit | 10 | 2 | 0 | 96 | 96 | 102 | 107 |
| Six registered bytes | 0 | 0 | 0 | 0 | 87 | 87 | 88 |
| All 64 registered bytes | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

The first row compares 576 pairs on the same surface. The other rows include all 9,216 pairs, counting incompatible group labels as separated. The last two columns count each candidate pair just once. The first union uses five matched times. The second allows each history its own time from the same list. Repeated failures explain why adding the entries across a row can overcount.

The [group bit](RingUnlabelled.md) distinguishes surfaces. It cannot correct ambiguity within a surface. At 155 seconds, for example, 12 pairs with surface 9 on both sides could already agree on the two ranks.

## Checks

The [implementation](rank_time.py) uses the original cell and checks rime against the center reading times exp(−0.55 Δt/3600), with Δt in seconds. It compares every interval decision with a code membership calculation, constructs common readings for first failures and checks the remaining ranks can be filled. Every failure on the full panel must also fail on the six selected bytes.

The [plan](RankTimePlan.md) and [results](rank-time.txt) concern overlap of possible codes. They give neither an error frequency nor a guarantee between readings. A [new selection](RankRepair.md) asks what fixed storage would cover these five times.

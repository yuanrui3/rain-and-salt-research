# What can the frost bytes tell a timing rule?

[Plan](ScheduleAliasPlan.md) · [All scores and timing choices](schedule-alias.txt) · [Calculation](schedule_alias.py) · [Checks](test_schedule_alias.py)

The [earlier rule](ScheduleProxy.md) let each history choose its update time independently. Here both weather histories use the same timing. Even with hindsight, **none of six corrections could beat the coarse solver on both shading errors using just the two total byte discrepancies**. Keeping the four signed discrepancies separate allowed three to do so. Giving the rule the coarse bytes as well raised that number to four. But [every pair whose choice mattered then had a unique key](ScheduleAliasSupport.md).

## A common timing without using the targets

For each time, sum the absolute differences between fitted and coarse frost bytes across the two histories. Choose the smaller sum, taking early on a tie. Both methods use the same choice. All six fits had higher roughness and normal contrast error than the coarse solver. The last two columns give the increase in millionths of the dimensionless measure. Ties and late choices count storm pairs out of 164. Different means the shared choice differed from the independent choice on at least one history.

| Fit | Ties | Late | Different | Roughness | Normal |
| --- | ---: | ---: | ---: | ---: | ---: |
| endpoint | 123 | 16 | 10 | +83.748 | +8.410 |
| history | 114 | 26 | 13 | +100.136 | +8.835 |
| schedule | 128 | 14 | 12 | +46.712 | +5.816 |
| both | 118 | 24 | 15 | +49.886 | +5.984 |
| main | 128 | 17 | 11 | +112.054 | +10.312 |
| scaled | 126 | 19 | 14 | +110.935 | +10.396 |

We retained reference coverage, the original assignment and the byte frost interface. Each measure compares predicted and reference wet-first minus dry-first contrasts across sixteen registered sites. A joint win requires each mean error to fall by more than 10⁻⁹.

## Could a better lookup succeed with the same information?

Group pairs that present exactly the same inputs to a timing rule. A deterministic lookup must give each group one answer. The following sets of inputs are successively more informative. The table lists fits for which at least one lookup wins on both channels.

| Input | Winning fits |
| --- | --- |
| Which sum is smaller or tied | none |
| Both sums | none |
| Four absolute differences | history, schedule |
| Four signed differences | history, schedule, both |
| Signed differences and coarse bytes | endpoint, history, schedule, both |
| Storm pair identity | endpoint, history, schedule, both |

To bound one channel, add up early and late error gaps separately in each group and keep the smaller total. If this fails the threshold, no shared policy can win both. Even randomizing within the group independently of storm identity cannot improve the expected score below this bound. Otherwise we must exhibit one policy for both channels. Here choosing the group minima for one channel always supplied such a witness when both individual bounds passed.

For the higher interaction weight (both), the four absolute differences gave the best possible roughness gap of −9.774 millionths and normal gap of +1.413. Preserving signs changed these separate minima to −30.882 and −0.420. We checked a single policy that improved both. The minima need not occur together.

This diagnostic uses previously inspected synthetic storms. Building the lookup sees the reference errors, and querying it requires both histories. No result here estimates the accuracy of a controller on a new storm.

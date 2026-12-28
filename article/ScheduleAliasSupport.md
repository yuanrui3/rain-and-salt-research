# When a lookup recognizes the storm itself

[Plan](ScheduleAliasSupportPlan.md) · [All group counts and bounds](schedule-alias-support.txt) · [Calculation](schedule_alias_support.py) · [Independent check](test_schedule_alias_support.py)

With all fitted and coarse frost bytes, the [lookup](ScheduleAlias.md) could match both individual error minima available from pair identity. **Every timing-sensitive pair had a unique byte pattern.** Of 164 pairs, from 38 to 50 were sensitive, depending on the fit. A pair counts as sensitive if switching the update time changes either fitted minus coarse shading error gap.

For each representation we let every key observed in at least two original folds have its own decision. All remaining keys shared one fallback timing. Even with hindsight to choose the fallback and all other decisions, none of the six fits gained on both channels for any of the six representations. In every case at least one individual minimum ruled out a joint gain. Requiring sensitive examples in both folds gave the same conclusion.

## How many sensitive pairs share a key with another sensitive pair in another fold?

| Fit | Sensitive | Absolute differences | Signed differences | All bytes |
| --- | ---: | ---: | ---: | ---: |
| endpoint | 44 | 18 | 13 | 0 |
| history | 50 | 25 | 15 | 0 |
| schedule | 39 | 20 | 8 | 0 |
| both | 48 | 21 | 14 | 0 |
| main | 38 | 22 | 15 | 0 |
| scaled | 40 | 24 | 14 | 0 |

For the higher interaction penalty the 48 sensitive pairs are spread across a sample with 98 full-byte keys, 94 of which occurred only once. Even an insensitive match would have counted under the first rule. No sensitive pair had one. This explains why the best full-byte result with a fallback reduces to the best single timing for everyone.

The fold labels here measure repeated inputs. We did not train or validate a timing predictor on separate folds. The models producing one fold’s predictions used other folds for training. A rule that interpolates between nearby keys lies outside this test.

[How many individual exceptions restore a win?](ScheduleAliasException.md)

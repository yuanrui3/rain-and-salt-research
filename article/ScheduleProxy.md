# Does choosing the smaller correction help?

[Plan](ScheduleProxyPlan.md) · [All four rules](schedule-proxy.txt) · [Calculation](schedule_proxy.py) · [Independent indexing and checks](test_schedule_proxy.py)

**None of the six corrections beat the coarse solver on either shading error** when each weather history chose the schedule with the smaller difference between the fitted and coarse frost bytes. That held both with reference coverage and with each predictor supplying its own coverage. Thickness contrast error also rose for every fit.

Unlike the [joint hindsight policy](ScheduleJoint.md), each history here can choose independently, without seeing its counterpart or the target. The rule still evaluates both timing options, starts from a fine reference state and breaks ties early. These differences prevent attributing the result solely to the absence of hindsight.

## The smaller-difference rule

Ties and late choices count histories out of 328. Mixed counts pairs out of 164 with a different timing for each history. Error columns give fitted minus coarse mean contrast error in millionths of the dimensionless channel measure using reference coverage.

| Fit | Ties | Late | Mixed | Roughness | Normal |
| --- | ---: | ---: | ---: | ---: | ---: |
| endpoint | 264 | 26 | 10 | +72.755 | +7.863 |
| history | 255 | 39 | 13 | +119.007 | +11.396 |
| schedule | 274 | 22 | 12 | +45.971 | +5.792 |
| both | 263 | 37 | 15 | +70.398 | +7.729 |
| main | 274 | 27 | 11 | +111.225 | +11.477 |
| scaled | 272 | 28 | 14 | +110.106 | +11.561 |

The bytes gave no preference on at least 255 histories for every fit. Always choosing early, always choosing late and choosing the larger difference also produced no joint shading win. This failure applies to these four rules on inspected synthetic histories. It does not establish a limit on other predictors or an improvement in computation time.

[What if both histories share one choice?](ScheduleAlias.md)

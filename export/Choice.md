# When the later visit wins only because the counter fell

An invented menu offers two visits to the same place. Each takes five minutes on site and twenty to return. They finish at minutes 42 and 60, so returns are at minutes 62 and 80. Each visit succeeds exactly when the assessed water exported since the start of the hour is at most 5 mm. Other conditions always pass. A score above 1/2 beats home. Ties between visits favor earlier return. A return exactly at sunset is excluded.

## One scalar test

At minute 42 the provisional hourly surplus is 679/125 mm, above 5. At minute 60 it is 22/5 mm, below 5. Each [reservoir rule](Irreversible.md) instead reaches a constant export before the first visit finishes. Its export at either time is 1521/280 minus its effective capacity, in millimetres.

| Rule | Scores at 42 and 60 | Sunset 81 | Sunset 80 | Sunset 62 |
| --- | --- | --- | --- | --- |
| Hourly surplus treated as export | 0, 1 | Late | Home | Home |
| Immediate export | 0, 0 | Home | Home | Home |
| Capacity 289/560 mm | 1, 1 | Early | Early | Home |
| Capacity 289/280 mm | 1, 1 | Early | Early | Home |
| Tie control | 1/2, 1/2 | Home | Home | Home |

These choices follow from the displayed scores and the strict deadline. They are constructed controls.

## Distribution-level check

Use the same weighted histories for both times. If export is nondecreasing on every path, then every late success was already an early success. Its probability cannot exceed the early one. If late beats home, early beats home too and wins on probability or return time. Thus a late selection is impossible in this specific menu. Requiring the same final export as the original falling example forces both visits to pass on that path, regardless of the intervening storage rule.

More generally write a and b for the early and late success probabilities. Let g be the probability of moving from failure to success and l the probability of moving the other way. Then b−a = g−l, so g ≥ max(0,b−a). This bound is tight over arbitrary joint distributions. Assign min(a,b) to success at both times, the positive differences to the two changes and 1−max(a,b) to failure at both times. A particular finite ensemble with indivisible weights may impose stronger restrictions. In the first row the necessary recovery mass is one.

This test only applies to this one threshold under unchanged support, weights and eligibility. A genuine photograph can improve with daylight or a new fruiting body. A rolling window can lose an old rain event. A forecast revision may change the weights. Separately sampled populations may not have a valid common history. None of those behaviors proves that a physical export went backwards.

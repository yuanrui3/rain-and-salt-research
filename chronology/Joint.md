# Did the forecast recover the same nights?

**Yes for the negative interactions.** With four bits of arrival frost, both fits got the same 14 negative nights right and missed the same eight. We could not tell this from [class counts](Accuracy.md) alone. Two sets of 14 out of 22 can have as few as six nights in common.

A negative interaction means the signed effect of idling with defrost versus parking was lower after wet-first weather than after cold-first weather. It does not specify the direction of either effect on its own.

## Where did the fits disagree?

We paired the two-second and ten-second forecasts for each synthetic night. Each forecast used a regression fitted at its own replay step. The table shows whether the predicted sign matched the fixed reference class. A zero prediction counts as a miss.

| Inputs | Reference | Both right | Only 2 s right | Only 10 s right | Both wrong |
|---|---|---:|---:|---:|---:|
| Weather and order | Positive | 486 | 0 | 0 | 0 |
| Weather and order | Negative | 0 | 0 | 1 | 21 |
| Plus arrival frost | Positive | 464 | 1 | 2 | 19 |
| Plus arrival frost | Negative | 14 | 0 | 0 | 8 |

Of the 19 positive nights missed at both steps with the frost reading, 15 received negative predictions twice and four received zero twice. Of the four nights with an unresolved reference sign, two received positive predictions twice, one received negative predictions twice and one changed from positive to negative. We kept those nights in the original error averages and excluded them from sign accuracy.

At ten seconds the single negative night already correct without the reading stayed correct. The reading recovered another 13. It also lost 20 positives, for a net loss of seven correct signs. At two seconds it recovered 14 negatives and lost 21 positives. **Equal net losses concealed different changes on individual nights.**

## Checks and limits

We matched training IDs, initial temperatures and the full ordered weather before comparing predictions. We kept the [original thresholds](../forecast/Signs.md) and verified every row and column total against the [published counts](results.txt). A separate centered singular value decomposition regrouped the subtraction by action and agreed on every prediction sign. An invented example realizes each possible overlap from six to fourteen with identical totals.

This [retrospective check](JointPlan.md) measures agreement across two refits on the same nights. A change can reflect the inputs, labels or fitted coefficients. The overlap does not measure generalization to new weather.

Run `python chronology/test_joint.py` and `python chronology/joint.py` from the repository root. The [full tables](joint.txt) list the earlier named forecast first in each sign pair. For example, `+-` means positive in the first forecast and negative in the second.

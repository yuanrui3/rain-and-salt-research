# Two rules can tie at each check and still disagree about repeated alarms

Suppose the glass clears at 5.75 seconds. A reviewer checks for false alarms at 6 and 7 seconds. Each time, two rules both alarm with probability 25%. Would the reviewer see equally many pairs of alarms?

**No.** In a synthetic [missing-input example](Dropout.md), the probability of two alarms rose from 6.25% with current evidence alone to 9.77% with history where available. Yet the chance of *at least one* alarm fell from 43.75% to 40.23%. A report giving only the two 25% rates would miss both changes.

## Why the alarms cluster

This is a secondary [planned calculation](JointRecoveryPlan.md) with the original [four-observation filter](README.md). Each distinct half-second observation independently flips with probability 1/4. A missing input at 4.5 or 5 seconds forces the fallback rule to use only the current observation at 6 seconds. At 7 seconds the history is complete again. Its inputs include that same 6-second observation. The current-only comparison uses two separate observations.

The chance of another alarm at 7 seconds given one at 6 seconds is 25/64 for fallback versus 1/4 for current alone. If the gap is instead at 5.5 seconds, both windows lose an input. Fallback then uses current evidence twice and the entire joint distribution agrees. This distinguishes the three apparent ties in the earlier analysis.

## Exact results at the primary noise level

Each row gives probability masses **in units of 1/256**, including the last two columns. The first bit refers to 6 seconds, the second to 7. A one means the score reached or exceeded one half. The glass is clear at both times.

| Rule and missing time | 00 | 01 | 10 | 11 | Mean rate | At least one |
|---|---:|---:|---:|---:|---:|---:|
| Current only, complete | 144 | 48 | 48 | 16 | 64 | 112 |
| Previous observation, complete | 48 | 16 | 144 | 48 | 128 | 208 |
| History or fallback, complete | 93 | 19 | 99 | 45 | 104 | 163 |
| Fallback, 4.5 or 5 s | 153 | 39 | 39 | 25 | 64 | 103 |
| Fallback, 5.5 s | 144 | 48 | 48 | 16 | 64 | 112 |
| Fallback, 6.5 s | 84 | 28 | 108 | 36 | 104 | 172 |

Deleting a sample outside the two windows leaves the complete result intact. Losing the 6- or 7-second observation leaves the comparison unresolved under all four rules. Of 14 possible single deletions, current and fallback each retain 12 pairs, previous retains 10 and strict history retains 8. The complete schedule is separate. These counts say nothing about how often images really go missing.

With no deletion the history mean is 13/32. Multiplying its marginal rates of 9/16 and 1/4 predicts 36/256 for two alarms. Reusing the actual observations gives 45/256. Redrawing the overlap independently hides the difference. Conversely, losing the 6.5-second sample makes fallback use current evidence at 7 seconds, so the product is exact. Here again the marginal rates alone do not distinguish the cases.

## Check by conditioning

After enumeration we derived a check for the 4.5- and 5-second gaps. For flip probability p below one half, let A be the alarm at 6 seconds. It equals the observed bit there. At 7 seconds the newest bit needs at least one earlier positive if it is positive and all three if it is negative. This follows from weights 8, 12, 18 and 27 with threshold 32.5.

* Given A = 1, a positive newest bit suffices. With a negative newest bit, both other earlier bits must be positive. For p above zero this gives p + p(1−p)².
* Given A = 0, only a positive newest bit with at least one of the two other earlier bits positive suffices. This gives p[1−p(1−p)].

Both marginal rates equal p. The excess probability of two alarms over the product is p²(1−p)². The chance of at least one alarm falls by exactly the same amount because the two probabilities sum to twice the mean rate.

At p = 1/8 the excess is 49/4096. At zero noise it vanishes and conditioning on a first current alarm is undefined. At p = 1/2 the calibrated current and previous scores always tie at threshold and always alarm. The weighted history still responds to the bits. Across all planned contrasts no strictly positive or negative mean difference changed to the opposite sign for either event measure. Ties could appear or disappear.

## Reproduction and limits

Run `python3 -IB test_joint_recovery.py` here. [Integer enumeration](joint_recovery.py) checks all 60 schedules against [conditional convolution](joint_recovery_oracle.py), the original marginal results and an explicit independent redraw. Run `python3 -IB joint_recovery.py` for the exact cells, control, conditional rates, contrasts and missing cases. Each line covers one noise level and one complete or single-deletion schedule. A missing tick is identified in half-seconds. Null denotes missing support or an undefined conditional rate.

For a future blinded replay, preserve the two judgments from each event together and keep the drive and storm groups intact. Two positive observations cannot establish continuous obstruction, and a late positive alone cannot establish a physical recurrence. These illustrative alarms are synthetic filter outputs. No camera images, openpilot predictions or driving outcomes entered the calculation. The original [field endpoints](../vision-replay/Protocol.md) remain unchanged.

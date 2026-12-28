# Three uncertain readings can still rule out a quiet ending

Suppose the last three observed hit minus miss differences are +14, −14 and 0 µm. Each alone can be quiet. Together they **cannot** be quiet under the same stable offset when each channel has a 1 µm residual allowance and a 9 µm offset allowance.

The observed baseline and true baseline are zero, so the offset difference must lie between −2 and +2 µm. The first reading can reach the quiet threshold of +10 only with a +2 offset difference and +2 residual difference. The second needs −2 for both. No fixed offset can satisfy both demands. The record must be censored, even though we cannot name a particular final sample that was definitely resolved.

## A one-pass check

Use the [given-record model](ContactBiasLoss.md) with every integer second through 12 observed. The earlier eligibility checks remain necessary. The check keeps two timestamps and a running offset interval, independent of the number of earlier readings.

1. Track the last time that could exceed 10 µm in magnitude and the last time that must exceed it. With allowable offset difference ±D and residual difference ±E, the largest possible magnitude given reading y is |y| + D + E. The smallest is max(0, |y| − D − E).
2. For the final three readings, intersect the offset range with each interval from y − 10 − E to y + 10 + E. All three share an offset even if calibration reset at second 6. An empty intersection forces censoring. Otherwise a quiet ending is feasible.
3. If no time can be resolved, report never. If the two timestamps agree, they identify the bracket's left endpoint. Otherwise report ambiguity.

Why is the last step sufficient? When the latest possible resolution is optional, one history can realize it and another can avoid it. Every later sample must be quiet. If the optional resolution falls in the final three, a quiet ending is feasible by step 2, so censoring is also undecided. This argument relies on free responses after baseline. A model restricting how quickly the surface can change would require different checks.

The [forward oracle](test_contact_bias_decision.py) agreed on 242 archived conditions and 7,546 constructed conditions. At residual bound 1 µm with stable offsets, the joint check identified 96 guaranteed censorings in 343 constructed triples. Looking for a single forced sample found none. These counts reflect the [chosen grid](ContactBiasDecisionPlan.md). The [complete table](contact-bias-decision.txt) includes all zero differences.

[How many readings must be retained to certify a final decision?](LossCertificate.md)

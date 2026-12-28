# Which readings must we keep to support a loss decision?

Suppose the complete hit minus miss record fixes the last resolved second at 8, with quiet samples through 12. We can discard the earlier post-baseline readings. We must keep **8, 9, 10, 11 and 12**. Dropping second 8 allows a history with no effect there. Dropping any later reading allows an unseen return.

This concerns the evidence needed after inspecting the record. It does not tell an observer when to stop collecting data. We keep both zero baseline readings and assume the [separate event and identity checks](Witness.md) remain available. The numeric model permits arbitrary responses after baseline and uses the [given-record calibration assumptions](ContactBiasDecision.md).

## The shortest sufficient sets

* **Never resolved.** Keep every second from 2 through 12. Any missing reading could exceed the threshold.
* **Final loss bracket.** Keep the left endpoint and every subsequent reading. A unique bracket forces resolution at that endpoint and quiet afterward. Earlier observed values cannot restrict the offset further because their true responses are free. The same argument shows every member of the suffix is necessary.
* **Censored.** Keep one conclusive reading in the last three, or two whose quiet offset intervals do not intersect. If there is no individually conclusive reading, each interval is nonempty. An empty common intersection then has a witness pair given by the largest lower endpoint and the smallest upper endpoint. All three readings share one offset in the model.
* **Ambiguous with complete data.** Deleting readings cannot restore uniqueness.

For the eleven invented curves, two calibration groupings and eleven residual bounds, 192 of 242 conditions were ambiguous. Of the other 50, 22 needed one reading to establish censoring, 25 needed a bracket suffix and three needed all eleven readings to certify no resolution. These counts exclude the two baseline samples.

In a separate grid of final triples, 96 of 343 required two readings to establish censoring with stable offsets and a 1 µm residual bound. At zero residual with an offset reset at second 6, 204 required two. These are counts of constructed cases. We [checked](test_loss_certificate.py) every one of the 2,048 post-baseline subsets for each archive condition and every final subset for each constructed triple. See the [plan](LossCertificatePlan.md) and [all results](loss-certificate.txt).

[How fast would calibration have to drift to change the decision?](ContactSlew.md)

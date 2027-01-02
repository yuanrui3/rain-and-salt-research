# O1ac · Receipt order clarification before evaluation

Use two independent blocks in [the plan](PublisherPlan.md). Crossing every main choice with every extra choice would put some extra candidates at or before the preceding extra receipt. Such a stream is impossible under the declared increasing clocks. Do not form that product.

Use a preceding extra start of 1 second. In block M set the first main offset to 25 ms minus one nanosecond, 25 ms, or 25 ms plus one nanosecond. Use the second main candidate in the first case only. In each case the available extra coincides with the selected main. In block E fix the main at 1.100 seconds, so every extra candidate is later than the preceding extra. For the −25 ms triplet expect selection indices 1, 1, 0. For the triplets at ±10 ms use index 0. Use both ID configurations for every case. Apply separate late-message probes at zero skew. Retain the original plans and record the total denominator. This clarification precedes all runs.

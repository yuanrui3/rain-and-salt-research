# How much work does the search avoid?

The [registered counts](Results.md) support a retrospective comparison with evaluating every interior position. Both strategies evaluate the two endpoints to find the times at which the material changes. The question here is how to obtain the weights by replay. Reading a previously stored stream is a different alternative.

The two accounting units answer different implementation questions. A **start** is one initial heat in one record and forecast. A **symbol** is the output for a single observation time at that heat. A whole trajectory can contain hundreds of symbols. Both strategies can share a start across many times, even if only one strategy avoids computing particular symbols.

| Bits | Starts, search | Starts, grid | Symbols, search | Symbols, grid | Fewer starts | Fewer symbols |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 19,962 | 19,962 | 9,838,099 | 9,838,099 | 0.0000% | 0.0000% |
| 4 | 110,741 | 113,118 | 10,567,192 | 13,240,533 | 2.1013% | 20.1906% |
| 8 | 732,952 | 1,710,078 | 11,539,316 | 71,567,973 | 57.1393% | 83.8764% |

These totals cover every record and all three forecasts once. They include 13,308 endpoint starts and 9,595,068 endpoint symbols on both sides, with no reuse between records. For each of 243,031 changed coordinates the interior search needs b symbols at width b. The full grid needs 2ᵇ−1. The starts come from the separate shared-query counts, because many times visit the same search node.

## Why the percentages differ

Suppose a start costs a and a symbol costs c, with common nonnegative prices and at least one positive price. Write H and S for the full-grid counts and h and s for the search counts. The relative reduction in this linear cost is

    1 − (a h + c s) / (a H + c S)
      = [a H (1 − h/H) + c S (1 − s/S)] / (a H + c S).

The two percentages in each row therefore bound the predicted reduction for this model. At four bits, a simulator that always produces a complete trajectory per start would see only the smaller reduction in its trajectory count. A solver that evaluates sparse timestamps directly can also exploit the larger reduction in symbols. The model omits scheduling, caching, branching and memory costs. Neither column is a measured speedup.

For a single requested record and forecast, the pooled percentages need not apply. The maximum four-bit search visited all 15 interior positions. The maximum eight-bit search visited 183 out of 255. The total amount of work and the latency of one request are separate design questions.

# Reconstructing the probability stream from replay

The [protocol](Plan.md) counts queries separately from shared bytes. Each successful width reproduces the original stream including its padding. Boundary storage remains 8,868 bytes and each saved liquid state still costs two bytes.

| Bits | Outcome | Weight bytes omitted |
| --- | --- | --- |
| 1 | exact | 30,379 |
| 4 | exact | 121,516 |
| 8 | exact | 243,031 |

| Bits | Air (°C) | Changes | Endpoint heats | Interior symbol queries | Shared interior heats | Full grid heats | Peak interior heats | First peak (°C, record) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | -2 | 63,612 | 4,436 | 63,612 | 2,218 | 2,218 | 1 | (-2, 0) |
| 1 | -3 | 86,747 | 4,436 | 86,747 | 2,218 | 2,218 | 1 | (-3, 0) |
| 1 | -4 | 92,672 | 4,436 | 92,672 | 2,218 | 2,218 | 1 | (-4, 0) |
| 1 | All | 243,031 | 13,308 | 243,031 | 6,654 | 6,654 | 1 | (-2, 0) |
| 4 | -2 | 63,612 | 4,436 | 254,448 | 31,455 | 33,270 | 15 | (-2, 0) |
| 4 | -3 | 86,747 | 4,436 | 346,988 | 32,862 | 33,270 | 15 | (-3, 0) |
| 4 | -4 | 92,672 | 4,436 | 370,688 | 33,116 | 33,270 | 15 | (-4, 0) |
| 4 | All | 243,031 | 13,308 | 972,124 | 97,433 | 99,810 | 15 | (-2, 0) |
| 8 | -2 | 63,612 | 4,436 | 508,896 | 206,010 | 565,590 | 172 | (-2, 261) |
| 8 | -3 | 86,747 | 4,436 | 693,976 | 248,993 | 565,590 | 176 | (-3, 1465) |
| 8 | -4 | 92,672 | 4,436 | 741,376 | 264,641 | 565,590 | 183 | (-4, 1460) |
| 8 | All | 243,031 | 13,308 | 1,944,248 | 719,644 | 1,696,770 | 183 | (-4, 1460) |

Each width pays for two endpoints per record and forecast. Shared counts combine times at the same interior heat within a record and forecast. Full grid evaluates all interior positions for records with at least one change. The peak counts interior heats for one record in one forecast. Record and query indices start at zero. All sums the counts and takes the first largest peak.

The comparison measures neither speed nor working memory. It assumes the sampled observation grid and its one-change guarantee.

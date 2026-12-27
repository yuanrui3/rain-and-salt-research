# When the order of record requests changes the preferred layout

For a single request, the [raw row](ReplayLocality.md) touches the fewest memory lines. For 16 consecutive rows, blocks of two do better. With 16 requests spaced 37 rows apart, raw wins again. Both traversals wrap around the 164-row array. The first tested batch size at which any compressed layout beats raw is 16 for consecutive requests and 64 for the spaced requests.

| Step | Rows | Raw | Separate streams | Block 1 | Block 2 | Block 4 | Block 8 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Either | 1 | 1.31 | 6.82 | 2.20 | 2.31 | 2.50 | 2.88 |
| 1 | 4 | 2.31 | 8.08 | 2.89 | 2.95 | 3.12 | 3.48 |
| 1 | 16 | 6.32 | 10.75 | 5.63 | 5.51 | 5.59 | 5.87 |
| 1 | 64 | 22.36 | 19.86 | 16.62 | 15.74 | 15.36 | 15.35 |
| 37 | 4 | 5.25 | 17.45 | 8.80 | 8.08 | 7.92 | 8.94 |
| 37 | 16 | 21.00 | 28.99 | 23.05 | 21.62 | 22.21 | 24.65 |
| 37 | 64 | 51.71 | 33.48 | 37.36 | 34.83 | 33.58 | 32.96 |
| Either | 164 | 54.80 | 33.70 | 37.55 | 34.98 | 33.70 | 33.08 |

Entries are mean distinct 64-byte lines per batch over all starting rows and byte alignments. A line counts only once in a batch. With 64 spaced requests the separate streams narrowly beat blocks of four despite requiring more than twice as many lines for single requests. Both have identical total size and coincide on a full sweep.

## Exact check

Sort the unique byte addresses requested, leaving out shared parameters. The empty set costs zero. Otherwise count one line for the first address. For a gap of g bytes to the next address, the probability of entering a different line under uniform alignment is min(g/64, 1). Sorted addresses never return to an earlier line, so adding these probabilities gives the exact expectation without assuming independence.

Enumerating all alignments agreed on 8,192 small subset and line-size combinations, every single-row request and selected starts at every batch size. Each full sweep gave the same result at every start and with either step. See the [plan](ReplayBatchPlan.md), [calculation](replay_batch.py) and [extrema and exact sums](replay-batch.txt). The traversals are constructed. A renderer's access pattern, cache replacement and decode cost could change the conclusion.

# Dense windows preserved the contact events

All four archived runs passed the [fixed replay checks](WindowPlan.md). For every partition, merging adjacent summaries in sequence and merging them in a balanced tree both reproduced the entire single-window summary. A separate scan of the flags agreed on all five statistics. Both manifests and the underlying records passed their integrity checks before replay. We did not repeat the simulation.

| Command | Queue capacity | Partitions checked | First load | Last load | Loaded intervals | Interruptions | Sustained clearance |
|---|---:|---:|---:|---:|---:|---:|---:|
| Hit | 8 | 144 | 554 | 1499 | 843 | 103 | 1507 |
| Miss | 2 | 144 | — | — | 0 | 0 | — |
| Hit | 2 | 144 | 554 | 1499 | 843 | 103 | 1507 |
| Miss | 8 | 144 | — | — | 0 | 0 | — |

Times are tick indices at 1 ms intervals. A dash means no qualifying event. The 144 partitions per run cover all phases of eight window lengths. They reuse the same ticks. Neither these partitions nor the queue capacities supply independent repetitions.

## What the encoder had to see

At 9 ms spacing, [no snapshot phase detected an interruption](SamplingResults.md). With 9 ms windows, all nine phases retained the count of 103 because the encoder processed every tick. It cannot recover events if the underlying stream has already been sampled sparsely. Sustained clearance describes the final uninterrupted stretch through tick 3999 and can only be confirmed retrospectively.

The [public code](window_replay.py) and [invented tests](test_window_summary.py) exercise the merges and direct scan. The pilot flags are private. Public checks can verify consistency with the published event counts but cannot regenerate this replay. These results say nothing about a production game's contact behavior, the size of a compressed stream, physical recovery or the visibility of the indentation.

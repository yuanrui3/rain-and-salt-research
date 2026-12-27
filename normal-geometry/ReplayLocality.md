# Same bytes, different read footprint

At **6,266 bytes** either layout recovered exactly the same quantized inputs. The original [separate streams](FrostReuse.md) needed 6.82 distinct 64-byte lines per single-row lookup on average. Storing anchors and exceptions together in blocks of four reduced that to 2.50. Contiguous raw rows still needed the fewest lines.

| Layout | Total bytes | Mean unique bytes read | Peak bytes read | Mean lines | Peak lines |
|---|---:|---:|---:|---:|---:|
| Raw | 7,616 | 21.00 | 21 | 1.3125 | 2 |
| Separate streams | 6,266 | 23.33 | 35 | 6.8210 | 10 |
| Block of 1 | 6,512 | 15.15 | 24 | 2.1995 | 4 |
| Block of 2 | 6,348 | 16.79 | 25 | 2.3057 | 4 |
| Block of 4 | 6,266 | 18.30 | 29 | 2.5030 | 4 |
| Block of 8 | 6,226 | 21.10 | 33 | 2.8771 | 5 |

The 4,172 shared bytes are included in total storage and assumed available during lookup. Each request selects one of 164 training rows and one of 64 possible byte alignments uniformly. For example, 20 alignments make a 21-byte contiguous record straddle two lines, giving 1 + 20/64. These counts describe requested bytes. Hardware may prefetch data, reuse lines or load wider words.

## Layout and checks

Each block begins with one 12-bit exception mask per row. Each row then stores 42 bits of anchors followed by its own coverage and frost exceptions. The bitstream has one final padding region. A 16-bit absolute bit address locates each block after the first. The four-row layout uses 40 such addresses, matching the two tables of 20 addresses in the original. Larger blocks reduce index storage and increase mask scanning.

All reverse lookups matched the raw rows. An independent calculation from the raw exception counts agreed with the traced byte sets. Controls covered zero, alternating and maximal exceptions. In the maximal case every compressed layout exceeded raw size, including 7,902 bytes for blocks of eight. The largest layout tested used 8,188 bytes, close to the fixed 8,192-byte format limit.

The [plan](ReplayLocalityPlan.md), [measurement code](replay_locality.py) and [full table](replay-locality.txt) concern exact replay of already rounded predictions. The [earlier rounding](ReplayMargin.md) can change which model wins under a common shift of storm weights. They do not measure GPU performance or image quality. [Batch requests](ReplayBatch.md) change the ranking.

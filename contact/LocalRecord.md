# A storage label can disagree with the generating position

The [explicit format](LocalWash.md) takes the smallest site index whose removal leaves one shared product among the multi-jump responses. It stores that site's independent rank and the shared rank of the remaining sites. Another valid index can describe the very same functions. We reject such alternative encodings so that one set of labeled responses has one byte representation.

| Sites | Bits | Bytes | Multiple valid indices out of 64 | Chosen index differed from generating index |
|---|---:|---:|---:|---:|
| 1 | 25 | 4 | 0 | 0 |
| 2 | 51 | 7 | 64 | 22 |
| 3 | 73 | 10 | 18 | 11 |
| 4 | 95 | 12 | 14 | 12 |
| 8 | 185 | 24 | 11 | 9 |
| 16 | 366 | 46 | 17 | 16 |
| 64 | 1,443 | 181 | 20 | 19 |

The draws sample uniform ranks conditional on the construction. They give no estimate of physical event frequencies. At two sites either index always works. At 64 sites the decoded functions matched in every trial, including the 19 with a different index. A query about where a particular event happened needs separate evidence.

The [protocol](LocalRecordPlan.md) includes every response pair at caps 3–6 and every triple at 3 and 4. We used literal function tables, tested canonical re-encoding and rejected malformed lengths, padding, indices, ranks and alternate labels. See the [record](local_record.py), [tests](test_local_record.py) and [results](local-record.txt). This record covers a single interval. Repeated skips may involve different sites.

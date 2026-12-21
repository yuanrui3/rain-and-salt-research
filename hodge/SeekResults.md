# A smaller archive can make a single visit more expensive

The [four-mode format](StripResults.md) used **18.3% fewer bytes than independent DEFLATE** for the 36 nonzero Direct records. With all visits included, compressing nine visits together produced a smaller archive than either independent encoding. Under a whole-group read policy the mean Direct payload fetched for a single visit rose from 67 to 442 bytes compared with four-mode storage.

These comparisons reuse one synthetic stamp and the same three quantized encodings of a change in surface slopes. Every lossless decoder recovers its own original bytes. The experiment does not compare the visual quality of the original encodings, which [differ in error](Results.md). All require the unstamped surface.

## One independently accessible record

The [protocol](SeekPlan.md) designated nonzero Direct records as primary. Each original record occupies 214 bytes. Four selects the shortest of four reversible layouts, including a mode byte. D1 uses raw DEFLATE or keeps the original if compression fails to shorten it. Both include four bytes per offset. Wins mean that Four used fewer bytes. Differences are Four minus D1.

| Family | Change | Count | Four | D1 | Difference | Wins | Ties | Losses |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Direct | nonzero | 36 | 3566 | 4366 | -800 | 36 | 0 | 0 |
| Direct | zero | 18 | 270 | 288 | -18 | 18 | 0 | 0 |
| Cosine | nonzero | 36 | 7203 | 7124 | 79 | 8 | 1 | 27 |
| Cosine | zero | 18 | 270 | 288 | -18 | 18 | 0 | 0 |
| Split | nonzero | 36 | 7580 | 7591 | -11 | 20 | 0 | 16 |
| Split | zero | 18 | 270 | 288 | -18 | 18 | 0 | 0 |

The Direct result did not generalize across transforms. Four lost 79 bytes overall on the nonzero Cosine records. Its advantage on nonzero Split was just 11 bytes. D1 used the original payload for six Split records. Those were the only fallbacks.

## Archive size and retrieval

![Direct archive size and average single-visit payload across five layouts](seek.svg)

Each row now includes all 54 visits per family, including the zero changes. D3 and D9 restart DEFLATE every three and nine visits respectively, within each sequence. Fixed requires no offsets. Stored bytes include offsets for all other formats. Read sizes exclude the resident index. They count the whole payload of a uniformly selected visit's group without caching. The [report](seek_report.py) gives exact means as fractions.

| Family | Format | Stored bytes | Mean read | Largest read |
|---|---|---:|---:|---:|
| Direct | Fixed | 11556 | 214.00 | 214 |
| Direct | Four | 3836 | 67.04 | 110 |
| Direct | D1 | 4654 | 82.19 | 138 |
| Direct | D3 | 3789 | 206.50 | 304 |
| Direct | D9 | 2674 | 441.67 | 445 |
| Cosine | Fixed | 11556 | 214.00 | 214 |
| Cosine | Four | 7473 | 134.39 | 205 |
| Cosine | D1 | 7412 | 133.26 | 212 |
| Cosine | D3 | 6511 | 357.72 | 514 |
| Cosine | D9 | 4865 | 806.83 | 825 |
| Split | Fixed | 11556 | 214.00 | 214 |
| Split | Four | 7850 | 141.37 | 212 |
| Split | D1 | 7879 | 141.91 | 214 |
| Split | D3 | 7056 | 388.00 | 557 |
| Split | D9 | 5364 | 890.00 | 900 |

**The index changed one ranking.** For Direct, D3 stored 47 fewer bytes than Four even though its payloads took 97 more bytes in total. D3 needed 18 offsets instead of 54, saving 144 bytes. As a post hoc accounting check, with two-byte offsets D3 would cost 25 bytes more than Four. D9 would still be smaller. No encoder was rerun for this calculation.

The comparison assumes a complete archive. A live predictor cannot use future visits to compress the current update. The experiment measures neither hardware traffic nor latency. It excludes decoder costs, the base surface and packaging. An implementation that reads prefixes or retains recently used groups would face different costs. The repeated visits and two assignments do not constitute independent scenes.

## Reproduction

Run `python hodge/seek_report.py` for the tables and `python hodge/test_seek_report.py` for an independent count. The [234 candidate streams](seek_streams.txt) include even the six discarded candidates. Hexadecimal text is for reproduction. The counts use binary lengths. The producing zlib build and runtime both reported 1.2.12. Run `python hodge/seek_candidates.py` to regenerate the text on that build. Other implementations can emit different valid compressed bytes. The [verifier](seek_verify.py) checks the archived bytes against the original records and reports any cross-version recompression differences separately. Run `python hodge/test_seek.py` and `python hodge/test_seek_verify.py` for invented payloads and corruption tests.

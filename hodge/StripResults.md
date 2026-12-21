# The zeros saved more space than their arrangement

At twelve seconds the stored stamp shrank from 214 to **77 bytes** with every original byte recoverable. The selected record took 81 bytes with a four-byte offset. Yet the [primary test](StripPlan.md) of spatial clustering failed. Encoding positions as an unordered set beat storing the first to last occupied position in each row.

This is the same [synthetic contact replay](Results.md) with its original quantization. Direct stores two components of a slope change. Cosine and Split transform the change first. All three require the unstamped surface. The lossless step preserves each code's own errors, including differences between codes.

![Two blocks per code at twelve seconds. Direct has 67 occupied coefficients, Cosine 293 and Split 323.](strip.svg)

## Why a compact footprint lost the primary test

For the analytic material on outgoing edges, just 67 of 412 Direct coefficients were nonzero. Their row spans enclosed 81 positions. Uniformly permuting positions within each block would enclose 153.65 on average. That is strong clustering in this example, but the 33 bytes of row limits saved just one byte over the 34-byte set description. Storing 14 interior zeros cost seven additional bytes.

The earlier check went the other way. At eight seconds, the set description took 45 bytes. The row limits saved twelve bytes and the extra values cost eight. Both checks gave the same Direct counts for incoming edges.

| Analytic Direct | Occupied | Enclosed | Permuted mean | Mask | Strip | Rank | Selected with offset |
|---|---:|---:|---:|---:|---:|---:|---:|
| 12 s out | 67 | 81 | 153.65 | 95 | 83 | 77 | 81 |
| 12 s in | 67 | 81 | 153.65 | 95 | 83 | 77 | 81 |
| 8 s out | 117 | 134 | 255.92 | 120 | 109 | 113 | 113 |
| 8 s in | 117 | 134 | 255.92 | 120 | 109 | 113 | 113 |

Each alternative includes a mode byte and the original two peak values. Framed Raw always takes 215 bytes. The comparison below uses the smaller original fixed-stride cost of 214.

## Where the saving comes from

Each row aggregates 36 nonzero records from six times, three materials and two assignments on **one trajectory**. The fixed baseline totals 7,704 bytes per row. The indexed total adds 144 bytes to the selected records. The last three columns compare each indexed record to 214 bytes.

| Code | Selected range | Selected total | Indexed total | Smaller | Equal | Larger |
|---|---:|---:|---:|---:|---:|---:|
| Direct | 68–110 | 3422 | 3566 | 36 | 0 | 0 |
| Cosine | 186–205 | 7059 | 7203 | 36 | 0 | 0 |
| Split | 201–212 | 7436 | 7580 | 27 | 3 | 6 |

For Direct, using Rank alone cost 3,482 bytes before offsets. Selecting Strip at 3, 7 and 8 seconds saved just 60 more bytes. Rank won at 10, 12 and 13 seconds. All 36 spans were shorter than their permutation means, but only 18 met both criteria. The indexed saving of 53.7% is mainly a consequence of omitting zeros.

Rank won all nonzero Cosine and Split cases. Strip expanded all 72 relative to the original record. Mask also expanded 22 Split records. No winning modes tied. Separately, all 18 zero-change cases per family selected 11 bytes with Rank, or 15 indexed. These are format costs. A system that already knows there is no change might need no stored update.

## What this says about compression

At twelve seconds on outgoing edges, Split had [lower normal error than Direct](Results.md) for the original equal 214-byte allocation. Repacking those same bytes left 211 for Split and 77 for Direct. The more accurate representation remained more accurate. Its storage advantage over the fixed record disappeared once we included the offset.

This is a CPU record comparison. It excludes decoder time, texture filtering, mip levels, allocation, the base surface and package compression. A local texture read could require unpacking an entire record. These totals cannot predict an installed game size or a frame rate. The counts are repeated observations, not independent scene samples.

## Reproduction

Run `python hodge/strip_score.py` to regenerate [all 162 rows](strip.txt). Each row checks all four round trips and independently reconstructs the encoded records. The final column counts occupied positions in the first block. Run `python hodge/strip_table.py` to recompute decisions and permutation means from the counts and `python hodge/strip_figure.py` for the diagram. The [format tests](test_strip_record.py) and [decision checks](test_strip_score.py) use invented inputs. The [report check](test_strip_report.py) verifies the tables against the archive.
